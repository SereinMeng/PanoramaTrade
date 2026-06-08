"""
API: 板块1 - 市场情绪全景看板
"""
from fastapi import APIRouter, Query

from services.market_service import MarketService

router = APIRouter(prefix="/api/market", tags=["市场情绪"])
service = MarketService()


@router.get("/latest")
async def get_latest():
    """获取最新市场情绪指标"""
    data = service.get_latest()
    return {"code": 0, "data": data}


@router.get("/history")
async def get_history(days: int = Query(7, description="查询天数")):
    """获取历史情绪走势数据"""
    data = service.get_history(days)
    return {"code": 0, "data": data}


@router.get("/profit-loss-score")
async def get_profit_loss_score():
    """获取赚钱效应/亏钱效应评分"""
    data = service.get_profit_loss_score()
    return {"code": 0, "data": data}


@router.get("/summary-cards")
async def get_summary_cards():
    """获取首页卡片式核心指标"""
    data = service.get_summary_cards()
    return {"code": 0, "data": data}
