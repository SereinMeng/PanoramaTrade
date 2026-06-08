"""
板块2: 连板梯队服务
"""
from datetime import datetime
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["stock_boards"]


class BoardService:

    def get_hierarchy(self, date: str = None) -> Dict[int, List[Dict]]:
        """
        获取连板梯队 (按高度分组)
        Returns: {高度: [股票列表]}
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        boards = db_client.find(
            COLLECTION,
            query={"date": date},
            sort=[("board_height", -1), ("first_seal_time", 1)],
            limit=500
        )

        # 按连板高度分组
        hierarchy = {}
        for b in boards:
            height = b.get("board_height", 1)
            if height not in hierarchy:
                hierarchy[height] = []
            hierarchy[height].append({
                "stock_code": b.get("stock_code"),
                "stock_name": b.get("stock_name"),
                "board_height": height,
                "board_type": b.get("board_type", "换手板"),
                "sector_name": b.get("sector_name", ""),
                "first_seal_time": b.get("first_seal_time", ""),
                "last_seal_time": b.get("last_seal_time", ""),
                "seal_amount": b.get("seal_amount", 0),
                "seal_ratio": b.get("seal_ratio", 0),
                "open_count": b.get("open_count", 0),
                "change_pct": b.get("change_pct", 0),
                "market_cap": b.get("market_cap", 0),
                "market_type": b.get("market_type", ""),
                "is_st": b.get("is_st", False),
            })

        return hierarchy

    def get_board_detail(self, stock_code: str, date: str = None) -> Optional[Dict]:
        """获取个股打板详细信息 (悬停展示)"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        results = db_client.find(
            COLLECTION,
            query={"stock_code": stock_code, "date": date},
            limit=1
        )
        return results[0] if results else None

    def filter_boards(self, filters: Dict) -> List[Dict]:
        """
        多维度筛选查询

        支持的筛选条件:
        - board_height: 连板高度
        - market_type: 板块类型 (主板/创业板(20%)/科创板(688)/北交所(30))
        - board_type: 涨停类型 (一字/T字/换手/反包)
        - sector_name: 题材名称
        - exclude_st: 排除ST
        - seal_time_before: 封板时间早于
        - market_cap_min/max: 市值范围
        - sort_field: 排序字段
        - sort_order: 排序方式
        """
        query = {"date": filters.get("date", datetime.now().strftime("%Y-%m-%d"))}

        if filters.get("board_height"):
            query["board_height"] = filters["board_height"]
        if filters.get("market_type"):
            query["market_type"] = filters["market_type"]
        if filters.get("board_type"):
            query["board_type"] = filters["board_type"]
        if filters.get("sector_name"):
            query["sector_name"] = filters["sector_name"]
        if filters.get("exclude_st", True):
            query["is_st"] = False
        if filters.get("seal_time_before"):
            query["first_seal_time"] = {"$lte": filters["seal_time_before"]}

        # 市值范围
        cap_query = {}
        if filters.get("market_cap_min"):
            cap_query["$gte"] = filters["market_cap_min"]
        if filters.get("market_cap_max"):
            cap_query["$lte"] = filters["market_cap_max"]
        if cap_query:
            query["market_cap"] = cap_query

        sort_field = filters.get("sort_field", "board_height")
        sort_order = -1 if filters.get("sort_order", "desc") == "desc" else 1

        return db_client.find(
            COLLECTION,
            query=query,
            sort=[(sort_field, sort_order)],
            limit=filters.get("limit", 200)
        )

    def get_statistics(self, date: str = None) -> Dict:
        """连板统计概览"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        pipeline = [
            {"$match": {"date": date}},
            {
                "$group": {
                    "_id": None,
                    "total_count": {"$sum": 1},
                    "avg_height": {"$avg": "$board_height"},
                    "max_height": {"$max": "$board_height"},
                    "first_board_count": {"$sum": {"$cond": [{"$eq": ["$board_height", 1]}, 1, 0]}},
                    "consecutive_count": {"$sum": {"$cond": [{"$gte": ["$board_height", 2]}, 1, 0]}},
                    "st_count": {"$sum": {"$cond": ["$is_st", 1, 0]}},
                }
            }
        ]
        stats = db_client.aggregate(COLLECTION, pipeline)
        if stats:
            return stats[0]
        return {"total_count": 0, "max_height": 0, "first_board_count": 0, "consecutive_count": 0, "avg_height": 0}
