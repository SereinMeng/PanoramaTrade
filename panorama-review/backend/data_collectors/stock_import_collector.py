"""
板块2: 连板梯队数据采集器
基于 stock_data_import 项目 (MySQL → MongoDB 同步)
位置: 桌面/stock_data_import/
"""
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional

import pymysql

from config import STOCK_IMPORT_CONFIG, MONGODB_CONFIG
from mongodb_client import db_client

logger = logging.getLogger(__name__)


class StockImportCollector:
    """
    连板梯队数据采集器
    从 MySQL instocks 数据库同步涨停/连板数据到 MongoDB
    源表前缀: zb(炸板), rdfx(热点分析), dting(涨停), ztb(涨停板)
    """

    COLLECTION = MONGODB_CONFIG["collections"]["stock_boards"]
    TIMESTAMP_DIR = os.path.join(os.path.dirname(__file__), "..", "sync_timestamps")

    def __init__(self):
        self.mysql_config = STOCK_IMPORT_CONFIG["mysql"]
        self.table_prefixes = STOCK_IMPORT_CONFIG["table_prefixes"]
        self.incremental_field = STOCK_IMPORT_CONFIG["incremental_field"]
        self.connection: Optional[pymysql.Connection] = None
        os.makedirs(self.TIMESTAMP_DIR, exist_ok=True)

    def _connect_mysql(self) -> bool:
        """连接 MySQL"""
        try:
            self.connection = pymysql.connect(
                host=self.mysql_config["host"],
                port=self.mysql_config["port"],
                user=self.mysql_config["user"],
                password=self.mysql_config["password"],
                database=self.mysql_config["database"],
                charset="utf8mb4",
                connect_timeout=10,
            )
            logger.info("MySQL 连接成功")
            return True
        except Exception as e:
            logger.error(f"MySQL 连接失败: {e}")
            return False

    def _get_tables(self) -> List[str]:
        """获取今日需要同步的表"""
        today = datetime.now().strftime("%Y%m%d")
        tables = []
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SHOW TABLES")
                for row in cursor.fetchall():
                    table_name = list(row.values())[0]
                    for prefix in self.table_prefixes:
                        if table_name == f"{prefix}{today}":
                            tables.append(table_name)
                            break
            logger.info(f"找到 {len(tables)} 个今日表: {tables}")
        except Exception as e:
            logger.error(f"获取表列表失败: {e}")
        return tables

    def _get_last_timestamp(self, table_name: str) -> int:
        """读取上次同步的时间戳"""
        ts_file = os.path.join(self.TIMESTAMP_DIR, f"{table_name}.txt")
        try:
            if os.path.exists(ts_file):
                with open(ts_file, "r") as f:
                    return int(f.read().strip())
        except Exception:
            pass
        return 0

    def _save_last_timestamp(self, table_name: str, timestamp: int):
        """保存同步时间戳"""
        ts_file = os.path.join(self.TIMESTAMP_DIR, f"{table_name}.txt")
        with open(ts_file, "w") as f:
            f.write(str(timestamp))

    def _classify_board_type(self, row: Dict) -> str:
        """根据数据判定涨停类型"""
        col3 = row.get("col_3", "")
        col4 = row.get("col_4", "")
        try:
            price = float(col3) if col3 and col3 != "0" else 0
            change_pct = float(col4) if col4 else 0
        except (ValueError, TypeError):
            return "换手板"

        # 一字板: 涨幅>=9.9% 且无开板记录(从col_data判断)
        if change_pct >= 9.9:
            return "换手板"
        return "换手板"

    def _classify_market_type(self, stock_code: str) -> str:
        """根据代码判断板块类型"""
        code = str(stock_code).zfill(6)
        if code.startswith("688"):
            return "科创板"
        elif code.startswith("300") or code.startswith("301"):
            return "创业板"
        elif code.startswith("8") or code.startswith("4"):
            return "北交所"
        else:
            return "主板"

    def _is_st(self, stock_name: str) -> bool:
        """判断是否ST股票"""
        return "ST" in str(stock_name).upper() if stock_name else False

    def sync_table(self, table_name: str) -> int:
        """同步单张表"""
        if not self.connection:
            if not self._connect_mysql():
                return 0

        last_ts = self._get_last_timestamp(table_name)

        try:
            with self.connection.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = f"SELECT * FROM `{table_name}` WHERE {self.incremental_field} > %s"
                cursor.execute(sql, (last_ts,))
                rows = cursor.fetchall()
        except Exception as e:
            logger.error(f"查询表 {table_name} 失败: {e}")
            return 0

        if not rows:
            logger.info(f"表 {table_name} 无新数据")
            return 0

        # 转换并存入 MongoDB
        documents = []
        max_ts = last_ts
        today = datetime.now().strftime("%Y-%m-%d")

        for row in rows:
            stock_code = str(row.get("col_1", "")).strip()
            stock_name = str(row.get("col_2", "")).strip()
            datestamp = row.get(self.incremental_field, 0)

            documents.append({
                "stock_code": stock_code,
                "stock_name": stock_name,
                "date": today,
                "current_price": self._safe_float(row.get("col_3", 0)),
                "change_pct": self._safe_float(row.get("col_4", 0)),
                "board_height": 1,  # 默认首板，需后续计算
                "board_type": self._classify_board_type(row),
                "market_type": self._classify_market_type(stock_code),
                "is_st": self._is_st(stock_name),
                "datestamp": datestamp,
                "source_table": table_name,
                "data_source": "mysql_sync",
            })

            if datestamp > max_ts:
                max_ts = datestamp

        # 批量插入
        count = db_client.insert_many(self.COLLECTION, documents)
        self._save_last_timestamp(table_name, max_ts)
        logger.info(f"表 {table_name} 同步完成: {count} 条记录")
        return count

    def sync_all(self) -> Dict[str, int]:
        """同步所有表"""
        if not self._connect_mysql():
            return {"error": "MySQL 连接失败"}

        tables = self._get_tables()
        results = {}
        for table_name in tables:
            try:
                count = self.sync_table(table_name)
                results[table_name] = count
            except Exception as e:
                logger.error(f"同步 {table_name} 异常: {e}")
                results[table_name] = -1

        self.close()
        return results

    @staticmethod
    def _safe_float(value, default=0.0) -> float:
        """安全转换为 float"""
        try:
            return float(value) if value else default
        except (ValueError, TypeError):
            return default

    def close(self):
        """关闭 MySQL 连接"""
        if self.connection:
            self.connection.close()
            logger.info("MySQL 连接已关闭")
            self.connection = None

    def get_board_hierarchy(self, date: str = None) -> List[Dict]:
        """获取连板梯队数据 (按连板高度排序)"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        results = db_client.find(
            self.COLLECTION,
            query={"date": date},
            sort=[("board_height", -1), ("first_seal_time", 1)],
            limit=500
        )
        return results

    def filter_boards(
        self,
        board_height: int = None,
        sector: str = None,
        market_type: str = None,
        board_type: str = None,
        exclude_st: bool = True,
        seal_time_before: str = None,
        market_cap_min: float = None,
        market_cap_max: float = None,
    ) -> List[Dict]:
        """多维度筛选连板个股"""
        query = {}
        if board_height:
            query["board_height"] = board_height
        if sector:
            query["sector_name"] = sector
        if market_type:
            query["market_type"] = market_type
        if board_type:
            query["board_type"] = board_type
        if exclude_st:
            query["is_st"] = False
        if seal_time_before:
            query["first_seal_time"] = {"$lte": seal_time_before}
        if market_cap_min or market_cap_max:
            cap_query = {}
            if market_cap_min:
                cap_query["$gte"] = market_cap_min
            if market_cap_max:
                cap_query["$lte"] = market_cap_max
            if cap_query:
                query["market_cap"] = cap_query

        return db_client.find(
            self.COLLECTION,
            query=query,
            sort=[("board_height", -1)],
            limit=200
        )
