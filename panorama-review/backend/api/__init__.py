"""
API 路由模块
"""
from .market_api import router as market_router
from .board_api import router as board_router
from .broken_api import router as broken_router
from .sector_api import router as sector_router
from .dragon_tiger_api import router as dragon_tiger_router
from .template_api import router as template_router
from .trading_api import router as trading_router
from .collector_api import router as collector_router

__all__ = [
    "market_router",
    "board_router",
    "broken_router",
    "sector_router",
    "dragon_tiger_router",
    "template_router",
    "trading_router",
    "collector_router",
]
