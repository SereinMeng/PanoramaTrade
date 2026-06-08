"""
API: 数据采集管理
手动触发数据采集、查看采集状态
"""
from typing import Optional
from fastapi import APIRouter, Query, UploadFile, File

from data_collectors.scheduler import DataScheduler
from data_collectors.dragon_tiger_collector import DragonTigerCollector

router = APIRouter(prefix="/api/collector", tags=["数据采集"])
scheduler = DataScheduler()
dt_collector = DragonTigerCollector()


@router.get("/status")
async def get_status():
    """获取数据采集状态"""
    data = scheduler.get_status()
    return {"code": 0, "data": data}


@router.post("/run/market-mood")
async def run_market_mood():
    """手动采集市场情绪数据"""
    scheduler.collect_market_mood()
    return {"code": 0, "message": "市场情绪数据采集已触发"}


@router.post("/run/stock-sync")
async def run_stock_sync():
    """手动同步连板梯队数据"""
    scheduler.sync_stock_boards()
    return {"code": 0, "message": "连板梯队数据同步已触发"}


@router.post("/run/broken-calc")
async def run_broken_calc():
    """手动计算炸板复盘数据"""
    scheduler.calc_broken_boards()
    return {"code": 0, "message": "炸板复盘计算已触发"}


@router.post("/run/sector-rotation")
async def run_sector_rotation():
    """手动采集题材轮动数据"""
    scheduler.collect_sector_rotation()
    return {"code": 0, "message": "题材轮动数据采集已触发"}


@router.post("/run/daily-all")
async def run_daily_all():
    """手动执行每日盘后全量任务"""
    scheduler.run_daily_jobs()
    return {"code": 0, "message": "每日盘后任务已执行"}


@router.post("/import/dragon-tiger")
async def import_dragon_tiger(file: UploadFile = File(...), trade_date: Optional[str] = None):
    """上传龙虎榜 Excel/CSV 文件导入"""
    import tempfile, os
    suffix = os.path.splitext(file.filename or "dragon_tiger.xlsx")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    count = dt_collector.import_file(tmp_path, trade_date)
    os.unlink(tmp_path)
    return {"code": 0, "data": {"imported": count}}
