"""
API: 板块4 - 题材板块轮动复盘
"""
from typing import Optional
from fastapi import APIRouter, Query

from services.sector_service import SectorService

router = APIRouter(prefix="/api/sector", tags=["题材轮动"])
service = SectorService()


@router.get("/list")
async def get_sectors():
    """获取所有题材板块"""
    data = service.get_latest_sectors()
    return {"code": 0, "data": data}


@router.get("/themes")
async def get_themes(theme_type: Optional[str] = Query(None, description="主线/支线/轮动")):
    """按类型获取题材"""
    if theme_type:
        data = service.get_themes_by_type(theme_type)
    else:
        data = service.get_latest_sectors()
    return {"code": 0, "data": data}


@router.get("/main-themes")
async def get_main_themes():
    """获取主线题材"""
    data = service.get_main_themes()
    return {"code": 0, "data": data}


@router.get("/timeline")
async def get_timeline(sector_name: Optional[str] = Query(None)):
    """获取题材涨停时间轴"""
    data = service.get_timeline(sector_name)
    return {"code": 0, "data": data}


@router.get("/trend/{sector_name}")
async def get_trend(sector_name: str, days: int = Query(3)):
    """获取题材近N日趋势"""
    data = service.get_sector_trend(sector_name, days)
    return {"code": 0, "data": data}


@router.get("/ranking")
async def get_ranking():
    """题材强度排名"""
    data = service.get_theme_ranking()
    return {"code": 0, "data": data}
