"""
API: 板块5 - 龙虎榜打板专项复盘
"""
from typing import Optional
from fastapi import APIRouter, Query

from services.dragon_tiger_service import DragonTigerService

router = APIRouter(prefix="/api/dragon-tiger", tags=["龙虎榜"])
service = DragonTigerService()


@router.get("/records")
async def get_records(trade_date: Optional[str] = Query(None)):
    """获取龙虎榜记录"""
    data = service.get_records_by_date(trade_date)
    return {"code": 0, "data": data, "count": len(data)}


@router.get("/stock/{stock_code}")
async def get_stock_detail(stock_code: str, trade_date: Optional[str] = Query(None)):
    """个股龙虎榜详情"""
    data = service.get_stock_detail(stock_code, trade_date)
    return {"code": 0, "data": data}


@router.get("/seat-ranking")
async def get_seat_ranking(
    seat_type: Optional[str] = Query(None, description="机构/量化/游资"),
    trade_date: Optional[str] = Query(None),
):
    """席位排名"""
    data = service.get_seat_ranking(seat_type, trade_date)
    return {"code": 0, "data": data}


@router.get("/theme-statistics")
async def get_theme_statistics(trade_date: Optional[str] = Query(None)):
    """题材统计 (龙虎榜维度)"""
    data = service.get_theme_statistics(trade_date)
    return {"code": 0, "data": data}


@router.get("/joint-buy")
async def get_joint_buy(trade_date: Optional[str] = Query(None)):
    """席位联动买入分析"""
    data = service.get_seat_joint_buy(trade_date)
    return {"code": 0, "data": data}


@router.get("/capital-flow")
async def get_capital_flow(trade_date: Optional[str] = Query(None)):
    """资金流向汇总"""
    data = service.get_capital_flow_summary(trade_date)
    return {"code": 0, "data": data}
