"""
个人交易量化复盘服务 (P0 第二个模块)
"""
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["trading_records"]


class TradingService:

    def import_delivery_note(self, file_path: str, broker: str = "auto") -> Dict:
        """
        交割单一键导入
        支持同花顺/东方财富/通达信等主流券商格式
        """
        try:
            if file_path.endswith(".csv"):
                df = pd.read_csv(file_path, encoding="gbk")
            else:
                df = pd.read_excel(file_path)
        except Exception as e:
            return {"success": False, "error": f"文件读取失败: {e}", "count": 0}

        # 自动识别券商格式
        records = self._parse_broker_format(df, broker)
        if not records:
            return {"success": False, "error": "未能解析交易记录，请检查文件格式", "count": 0}

        # 存入 MongoDB
        saved = 0
        for record in records:
            if db_client.insert_one(COLLECTION, record):
                saved += 1

        return {"success": True, "count": saved, "trades": saved}

    def _parse_broker_format(self, df: pd.DataFrame, broker: str) -> List[Dict]:
        """自动适配不同券商格式"""
        records = []

        # 标准化列名映射
        col_map = {
            # 同花顺格式
            "成交日期": "trade_date", "证券代码": "stock_code", "证券名称": "stock_name",
            "买卖标志": "trade_type", "成交价格": "price", "成交数量": "quantity",
            "成交金额": "amount", "手续费": "fee", "发生金额": "net_amount",
            # 东方财富格式
            "交易日期": "trade_date", "股票代码": "stock_code", "股票名称": "stock_name",
            "买卖方向": "trade_type", "成交价": "price",
            "成交量": "quantity", "成交额": "amount",
            # 通达信格式
            "日期": "trade_date", "代码": "stock_code", "名称": "stock_name",
            "操作": "trade_type", "价格": "price", "数量": "quantity",
        }
        df.rename(columns=col_map, inplace=True)

        for _, row in df.iterrows():
            try:
                stock_code = str(row.get("stock_code", "")).strip().zfill(6)
                if not stock_code or len(stock_code) < 6:
                    continue

                trade_type_raw = str(row.get("trade_type", ""))
                is_buy = "买" in trade_type_raw or "买入" in trade_type_raw
                trade_type = "买入" if is_buy else "卖出"

                price = float(row.get("price", 0))
                quantity = int(float(row.get("quantity", 0)))
                amount = float(row.get("amount", price * quantity))

                # 自动识别打板交易 (买入价 >= 9%涨幅 or 19%涨幅)
                is_board_trade = False
                if is_buy and price > 0:
                    # 简单判断: 如果买入价格接近涨停价，标记为打板交易
                    change_pct = row.get("change_pct", 0)
                    try:
                        change_pct = float(change_pct)
                    except (ValueError, TypeError):
                        change_pct = 0
                    if change_pct >= 9.0:
                        is_board_trade = True

                record = {
                    "trade_date": str(row.get("trade_date", "")),
                    "stock_code": stock_code,
                    "stock_name": str(row.get("stock_name", "")),
                    "trade_type": trade_type,
                    "trade_time": str(row.get("trade_time", row.get("成交时间", ""))),
                    "price": price,
                    "quantity": quantity,
                    "amount": amount,
                    "fee": float(row.get("fee", 0)),
                    "profit_loss": float(row.get("profit_loss", row.get("盈亏", 0))),
                    "is_board_trade": is_board_trade,
                    "broker": broker,
                }
                records.append(record)
            except (ValueError, TypeError) as e:
                continue

        return records

    def get_trading_records(self, trade_date: str = None, **filters) -> List[Dict]:
        """查询交易记录"""
        query = {}
        if trade_date:
            query["trade_date"] = trade_date
        if filters.get("stock_code"):
            query["stock_code"] = filters["stock_code"]
        if filters.get("is_board_trade") is not None:
            query["is_board_trade"] = filters["is_board_trade"]

        return db_client.find(
            COLLECTION,
            query=query,
            sort=[("trade_date", -1)],
            limit=filters.get("limit", 100)
        )

    def get_board_trade_stats(self, start_date: str = None, end_date: str = None) -> Dict:
        """打板交易核心指标量化"""
        query = {"is_board_trade": True}
        if start_date:
            query["trade_date"] = {"$gte": start_date}
        if end_date:
            query.setdefault("trade_date", {})["$lte"] = end_date

        records = db_client.find(COLLECTION, query=query, limit=1000)

        if not records:
            return {"message": "无打板交易记录"}

        # 计算核心指标
        total = len(records)
        win_trades = [r for r in records if r.get("profit_loss", 0) > 0]
        lose_trades = [r for r in records if r.get("profit_loss", 0) < 0]
        win_count = len(win_trades)
        lose_count = len(lose_trades)

        # 炸板率 (打板买入但最终亏损的交易)
        board_buys = [r for r in records if r["trade_type"] == "买入"]
        broken_count = len([r for r in board_buys if r.get("profit_loss", 0) < -5])

        profits = [r.get("profit_loss", 0) for r in records]
        win_profits = [r.get("profit_loss", 0) for r in win_trades]
        lose_losses = [abs(r.get("profit_loss", 0)) for r in lose_trades]

        return {
            "total_trades": total,
            "win_count": win_count,
            "lose_count": lose_count,
            "win_rate": round(win_count / total * 100, 1) if total > 0 else 0,
            "broken_rate": round(broken_count / len(board_buys) * 100, 1) if board_buys else 0,
            "avg_profit_loss_ratio": round(sum(profits) / total, 2) if total > 0 else 0,
            "avg_win": round(sum(win_profits) / win_count, 2) if win_count > 0 else 0,
            "avg_loss": round(sum(lose_losses) / lose_count, 2) if lose_count > 0 else 0,
            "max_profit": max(profits) if profits else 0,
            "max_loss": min(profits) if profits else 0,
            "avg_hold_days": 0,  # 需持仓周期数据
        }

    def save_review_note(self, trade_id: str, note: Dict) -> bool:
        """保存交易复盘记录"""
        # trade_id 是 MongoDB _id
        from bson import ObjectId
        try:
            db_client.get_collection(COLLECTION).update_one(
                {"_id": ObjectId(trade_id)},
                {"$set": {
                    "buy_reason": note.get("buy_reason", ""),
                    "sell_reason": note.get("sell_reason", ""),
                    "review_notes": note.get("review_notes", ""),
                    "is_correct": note.get("is_correct"),
                    "tags": note.get("tags", []),
                    "updated_at": datetime.now(),
                }}
            )
            return True
        except Exception:
            return False
