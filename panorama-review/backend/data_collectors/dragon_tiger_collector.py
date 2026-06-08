"""
板块5: 龙虎榜数据采集器
基于 dragon_tiger_replay-Date 项目 (Excel 解析 → MongoDB)
位置: 桌面/dragon_tiger_replay-Date/
"""
import re
import logging
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict, Optional

import pandas as pd

from config import DRAGON_TIGER_CONFIG, MONGODB_CONFIG
from mongodb_client import db_client

logger = logging.getLogger(__name__)


class DragonTigerCollector:
    """
    龙虎榜数据采集器
    解析 Excel/CSV 龙虎榜数据，存入 MongoDB
    """

    COLLECTION = MONGODB_CONFIG["collections"]["dragon_tiger_records"]

    def __init__(self):
        cfg = DRAGON_TIGER_CONFIG
        self.data_dir = Path(cfg["data_dir"])
        self.output_dir = Path(cfg["output_dir"])
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.thematic_keywords = cfg["thematic_keywords"]
        self.seat_type_keywords = cfg["seat_type_keywords"]
        self.date_format = cfg["date_format"]

    def classify_seat_type(self, seat_name: str) -> str:
        """分类席位类型"""
        for seat_type, keywords in self.seat_type_keywords.items():
            for kw in keywords:
                if kw in str(seat_name):
                    return seat_type
        return "游资"

    def classify_themes(self, stock_name: str, sector_info: str = "") -> List[str]:
        """分类题材"""
        text = f"{stock_name} {sector_info}"
        themes = []
        for theme, keywords in self.thematic_keywords.items():
            for kw in keywords:
                if kw in text:
                    themes.append(theme)
                    break
        return themes if themes else ["其他"]

    def parse_excel(self, file_path: Path, trade_date: Optional[date] = None) -> List[Dict]:
        """
        解析龙虎榜 Excel/CSV 文件

        支持两种格式:
        1. 标准龙虎榜格式: 股票代码, 股票名称, 席位名称, 买入金额, 卖出金额...
        2. 简化格式: code, name, seat, buy, sell...
        """
        logger.info(f"解析文件: {file_path}")

        try:
            if file_path.suffix.lower() in (".xlsx", ".xls"):
                df = pd.read_excel(file_path)
            else:
                df = pd.read_csv(file_path)
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            return []

        # 标准化列名
        col_map = {
            "股票代码": "stock_code", "code": "stock_code",
            "股票名称": "stock_name", "name": "stock_name",
            "席位名称": "seat_name", "seat": "seat_name",
            "买入金额": "buy_amount", "buy": "buy_amount",
            "卖出金额": "sell_amount", "sell": "sell_amount",
            "净买入": "net_amount", "net": "net_amount",
            "买入金额(万)": "buy_amount",
            "卖出金额(万)": "sell_amount",
        }
        df.rename(columns=col_map, inplace=True)

        # 提取交易日期
        if trade_date is None:
            trade_date = self._extract_date_from_filename(file_path.name)

        records = []
        for _, row in df.iterrows():
            stock_code = str(row.get("stock_code", "")).strip().zfill(6)
            stock_name = str(row.get("stock_name", "")).strip()
            seat_name = str(row.get("seat_name", "")).strip()

            if not stock_code or not seat_name:
                continue

            buy_amount = self._safe_float(row.get("buy_amount", 0))
            sell_amount = self._safe_float(row.get("sell_amount", 0))
            net_amount = row.get("net_amount", buy_amount - sell_amount)
            if isinstance(net_amount, (int, float)):
                pass
            else:
                net_amount = buy_amount - sell_amount

            record = {
                "stock_code": stock_code,
                "stock_name": stock_name,
                "trade_date": trade_date.isoformat() if trade_date else "",
                "seat_name": seat_name,
                "seat_type": self.classify_seat_type(seat_name),
                "buy_amount": buy_amount,
                "sell_amount": sell_amount,
                "net_amount": float(net_amount),
                "themes": self.classify_themes(stock_name, str(row.get("sector", ""))),
                "is_limit_up": True,  # 龙虎榜只关注涨停股
                "data_source": "excel_import",
            }
            records.append(record)

        logger.info(f"解析完成: {len(records)} 条记录")
        return records

    def import_file(self, file_path: str, trade_date: str = None) -> int:
        """导入文件到 MongoDB"""
        path = Path(file_path)
        if not path.exists():
            logger.error(f"文件不存在: {file_path}")
            return -1

        td = None
        if trade_date:
            try:
                td = date.fromisoformat(trade_date)
            except ValueError:
                logger.error(f"日期格式错误: {trade_date}")

        records = self.parse_excel(path, td)
        if not records:
            return 0

        # 去重后插入
        saved = 0
        for record in records:
            query = {
                "stock_code": record["stock_code"],
                "seat_name": record["seat_name"],
                "trade_date": record["trade_date"],
            }
            record["created_at"] = datetime.now()

            if db_client.upsert_one(self.COLLECTION, query, record):
                saved += 1

        logger.info(f"导入完成: {saved} 条记录")
        return saved

    def get_records_by_date(self, trade_date: str) -> List[Dict]:
        """按日期查询龙虎榜记录"""
        return db_client.find(
            self.COLLECTION,
            query={"trade_date": trade_date},
            limit=500
        )

    def get_seat_statistics(self, trade_date: str = None) -> List[Dict]:
        """获取席位统计"""
        pipeline = []
        if trade_date:
            pipeline.append({"$match": {"trade_date": trade_date}})

        pipeline.extend([
            {
                "$group": {
                    "_id": {"seat_name": "$seat_name", "seat_type": "$seat_type"},
                    "total_buy": {"$sum": "$buy_amount"},
                    "total_sell": {"$sum": "$sell_amount"},
                    "net_amount": {"$sum": "$net_amount"},
                    "record_count": {"$sum": 1},
                    "stocks": {"$addToSet": "$stock_name"},
                    "themes": {"$addToSet": "$themes"},
                }
            },
            {"$sort": {"net_amount": -1}},
        ])
        return db_client.aggregate(self.COLLECTION, pipeline)

    def get_theme_statistics(self, trade_date: str = None) -> List[Dict]:
        """获取题材统计"""
        pipeline = []
        if trade_date:
            pipeline.append({"$match": {"trade_date": trade_date}})

        pipeline.extend([
            {"$unwind": "$themes"},
            {
                "$group": {
                    "_id": "$themes",
                    "total_buy": {"$sum": "$buy_amount"},
                    "total_sell": {"$sum": "$sell_amount"},
                    "net_amount": {"$sum": "$net_amount"},
                    "stock_count": {"$addToSet": "$stock_code"},
                    "seat_count": {"$addToSet": "$seat_name"},
                }
            },
            {"$sort": {"net_amount": -1}},
        ])
        return db_client.aggregate(self.COLLECTION, pipeline)

    def get_hot_sectors(self, trade_date: str = None, limit: int = 10) -> List[Dict]:
        """获取热门板块 TOP N"""
        themes = self.get_theme_statistics(trade_date)
        return themes[:limit]

    def _extract_date_from_filename(self, filename: str) -> Optional[date]:
        """从文件名提取日期"""
        patterns = [
            r"(\d{4})-(\d{2})-(\d{2})",
            r"(\d{4})(\d{2})(\d{2})",
            r"(\d{4})_(\d{2})_(\d{2})",
        ]
        for pattern in patterns:
            match = re.search(pattern, filename)
            if match:
                groups = match.groups()
                try:
                    return date(int(groups[0]), int(groups[1]), int(groups[2]))
                except ValueError:
                    continue
        return date.today()

    @staticmethod
    def _safe_float(value, default=0.0) -> float:
        try:
            return float(value) if value and value != "-" else default
        except (ValueError, TypeError):
            return default
