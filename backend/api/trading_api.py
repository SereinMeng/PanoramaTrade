"""
API: 个人交易量化复盘 (P0 第二个模块)
"""
from typing import Optional
from fastapi import APIRouter, Query, UploadFile, File, Body

from services.trading_service import TradingService

router = APIRouter(prefix="/api/trading", tags=["交易复盘"])
service = TradingService()


@router.post("/import")
async def import_delivery_note(file: UploadFile = File(...), broker: str = "auto"):
    """交割单一键导入"""
    import tempfile, os
    suffix = os.path.splitext(file.filename or "trade.xlsx")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    result = service.import_delivery_note(tmp_path, broker)
    os.unlink(tmp_path)
    return {"code": 0, "data": result}


@router.get("/records")
async def get_records(
    trade_date: Optional[str] = Query(None),
    stock_code: Optional[str] = Query(None),
    is_board_trade: Optional[bool] = Query(None),
    limit: int = Query(100),
):
    """查询交易记录"""
    data = service.get_trading_records(
        trade_date=trade_date,
        stock_code=stock_code,
        is_board_trade=is_board_trade,
        limit=limit,
    )
    return {"code": 0, "data": data}


@router.get("/board-stats")
async def get_board_trade_stats(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
):
    """打板交易核心指标量化"""
    data = service.get_board_trade_stats(start_date, end_date)
    return {"code": 0, "data": data}


@router.post("/review/{trade_id}")
async def add_review_note(trade_id: str, note: dict = Body(...)):
    """添加交易复盘记录"""
    success = service.save_review_note(trade_id, note)
    return {"code": 0, "success": success}
