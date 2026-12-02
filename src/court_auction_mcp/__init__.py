"""법원경매 데이터 수집기 · SIONLAB."""
__version__ = '0.2.2'

from .service import AuctionService
from .models import AuctionError
__all__=['AuctionService','AuctionError']
