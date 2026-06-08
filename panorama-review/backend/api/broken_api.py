"""
API: 板块3 - 炸板全分类复盘 ⭐ 新建板块
"""
from typing import Optional
from fastapi import APIRouter, Query

from services.broken_service import BrokenService

router = APIRouter(prefix="/api/broken", tags=["炸板复盘"])
service = BrokenService()


@router.get("/list")
async def get_broken_list(
    date: Optional[str] = Query(None),
    sector: Optional[str] = Query(None, description="题材筛选"),
    board_height: Optional[int] = Query(None, description="连板高度"),
    re_seal_status: Optional[str] = Query(None, description="回封状态"),
    open_count_min: Optional[int] = Query(None, description="最少开板次数"),
    turnover_min: Optional[float] = Query(None, description="最低换手率"),
    market_cap_min: Optional[float] = Query(None),
    market_cap_max: Optional[float] = Query(None),
    sort_field: str = Query("daily_drop_pct"),
    sort_order: str = Query("desc"),
    limit: int = Query(200),
):
    """获取炸板股列表 (支持多维筛选)"""
    data = service.get_broken_boards(
        date=date,
        sector=sector,
        board_height=board_height,
        re_seal_status=re_seal_status,
        open_count_min=open_count_min,
        turnover_min=turnover_min,
        market_cap_min=market_cap_min,
        market_cap_max=market_cap_max,
        sort_field=sort_field,
        sort_order=sort_order,
        limit=limit,
    )
    return {"code": 0, "data": data, "count": len(data)}


@router.get("/sector-breakdown")
async def get_sector_breakdown(date: Optional[str] = Query(None)):
    """炸板板块分布统计"""
    data = service.get_sector_breakdown(date)
    return {"code": 0, "data": data}


@router.get("/common-features")
async def get_common_features(date: Optional[str] = Query(None)):
    """炸板共性特征分析"""
    data = service.get_common_features(date)
    return {"code": 0, "data": data}
