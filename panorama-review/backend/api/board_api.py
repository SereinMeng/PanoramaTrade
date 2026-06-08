"""
API: 板块2 - 连板梯队全景表
"""
from typing import Optional
from fastapi import APIRouter, Query

from services.board_service import BoardService

router = APIRouter(prefix="/api/board", tags=["连板梯队"])
service = BoardService()


@router.get("/hierarchy")
async def get_hierarchy(date: Optional[str] = Query(None)):
    """获取连板梯队 (按高度分组)"""
    data = service.get_hierarchy(date)
    return {"code": 0, "data": data}


@router.get("/detail/{stock_code}")
async def get_detail(stock_code: str, date: Optional[str] = Query(None)):
    """获取个股打板详情 (悬停展示)"""
    data = service.get_board_detail(stock_code, date)
    return {"code": 0, "data": data}


@router.get("/filter")
async def filter_boards(
    board_height: Optional[int] = Query(None, description="连板高度"),
    market_type: Optional[str] = Query(None, description="板块类型: 主板/创业板/科创板/北交所"),
    board_type: Optional[str] = Query(None, description="涨停类型: 一字板/T字板/换手板/反包板"),
    sector_name: Optional[str] = Query(None, description="题材名称"),
    exclude_st: bool = Query(True, description="排除ST"),
    seal_time_before: Optional[str] = Query(None, description="封板时间早于 HH:MM"),
    market_cap_min: Optional[float] = Query(None, description="最小流通市值(亿)"),
    market_cap_max: Optional[float] = Query(None, description="最大流通市值(亿)"),
    sort_field: str = Query("board_height", description="排序字段"),
    sort_order: str = Query("desc", description="排序方式"),
    limit: int = Query(200, description="返回条数"),
    date: Optional[str] = Query(None, description="日期 YYYY-MM-DD"),
):
    """多维度筛选连板个股"""
    filters = {k: v for k, v in locals().items() if v is not None}
    data = service.filter_boards(filters)
    return {"code": 0, "data": data, "count": len(data)}


@router.get("/statistics")
async def get_statistics(date: Optional[str] = Query(None)):
    """获取连板统计概览"""
    data = service.get_statistics(date)
    return {"code": 0, "data": data}
