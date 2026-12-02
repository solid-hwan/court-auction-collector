"""소스·가상 예제만 선별하여 재현 가능한 ZIP과 SHA-256을 만든다."""
import argparse
import hashlib
import json
from pathlib import Path
import tomllib
import unicodedata
import zipfile

ROOT=Path(__file__).resolve().parents[1]
TOP=('README.md','AGENTS.md','CLAUDE.md','CONTRIBUTING.md','LICENSE','NOTICE.md','CHANGELOG.md','pyproject.toml','requirements.lock','setup-lab.py','.gitignore',
     '지역별/README.md','지역별/지역찾기-가이드.md','지역별/지역선택.py')
PATTERNS=('src/**/*.py','src/**/*.json','tests/*.py','examples/*.py','examples/*.json','examples/*.md','docs/*.md','docs/*.json','tools/*.py','.github/workflows/*.yml')


def selected_files():
    paths={ROOT/p for p in TOP}
    for pattern in PATTERNS:
        paths.update(ROOT.glob(pattern))
    return sorted(p for p in paths if p.is_file() and '__pycache__' not in p.parts)


def build(destination):
    version=tomllib.loads((ROOT/'pyproject.toml').read_text())['project']['version']
    prefix='court-auction-mcp-'+version
    destination=Path(destination); destination.mkdir(parents=True,exist_ok=True)
    archive=destination/(prefix+'.zip')
    if archive.exists():
        raise SystemExit('기존 ZIP을 덮어쓰지 않습니다. 새 출력 폴더를 지정하세요.')
    # ZIP 경로는 호스트 파일시스템의 한글 정규화 방식과 구분자를 따르지 않는다.
    contents = {}
    for path in selected_files():
        name = unicodedata.normalize('NFC', path.relative_to(ROOT).as_posix())
        if name in contents:
            raise ValueError(f'중복된 ZIP 경로: {name}')
        contents[name] = path.read_bytes()
    contents = dict(sorted(contents.items()))
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in contents.items()}
    manifest = {'version': version, 'files': hashes, 'data': 'synthetic examples only; no live DB, cookies or responses'}
    contents['SOURCE_MANIFEST.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode()
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as bundle:
        for name,content in contents.items():
            info=zipfile.ZipInfo(prefix+'/'+name,date_time=(2026,10,26,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED; info.external_attr=0o644<<16
            bundle.writestr(info,content)
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    (destination/(prefix+'.sha256')).write_text(digest+'  '+archive.name+'\n')
    return {'archive':str(archive),'sha256':digest,'files':len(contents)}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True)
    print(json.dumps(build(p.parse_args().output),ensure_ascii=False))
