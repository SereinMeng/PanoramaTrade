"""
板块3: 炸板复盘服务 ⭐ 新建板块
"""
from datetime import datetime
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["broken_boards"]


class BrokenService:

    def get_broken_boards(self, date: str = None, **filters) -> List[Dict]:
        """获取炸板股列表 (支持多维筛选)"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = {"date": date}
        if filters.get("sector"):
            query["sector_name"] = filters["sector"]
        if filters.get("board_height"):
            query["board_height"] = filters["board_height"]
        if filters.get("re_seal_status"):
            query["re_seal_status"] = filters["re_seal_status"]
        if filters.get("open_count_min"):
            query["open_count"] = {"$gte": filters["open_count_min"]}

        # 换手率筛选
        if filters.get("turnover_min"):
            query["turnover_rate"] = {"$gte": filters["turnover_min"]}

        # 市值范围
        cap_query = {}
        if filters.get("market_cap_min"):
            cap_query["$gte"] = filters["market_cap_min"]
        if filters.get("market_cap_max"):
            cap_query["$lte"] = filters["market_cap_max"]
        if cap_query:
            query["market_cap"] = cap_query

        sort_field = filters.get("sort_field", "daily_drop_pct")
        sort_order = -1 if filters.get("sort_order", "desc") == "desc" else 1

        return db_client.find(
            COLLECTION,
            query=query,
            sort=[(sort_field, sort_order)],
            limit=filters.get("limit", 200)
        )

    def get_sector_breakdown(self, date: str = None) -> List[Dict]:
        """炸板板块分布统计"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        pipeline = [
            {"$match": {"date": date}},
            {
                "$group": {
                    "_id": "$sector_name",
                    "broken_count": {"$sum": 1},
                    "avg_drop": {"$avg": "$daily_drop_pct"},
                    "max_drop": {"$max": "$daily_drop_pct"},
                    "stocks": {
                        "$push": {
                            "code": "$stock_code",
                            "name": "$stock_name",
                            "drop": "$daily_drop_pct",
                            "board_height": "$board_height",
                            "is_leader": "$is_leader",
                        }
                    },
                    "leader_count": {"$sum": {"$cond": ["$is_leader", 1, 0]}},
                }
            },
            {"$sort": {"broken_count": -1}},
        ]
        return db_client.aggregate(COLLECTION, pipeline)

    def get_common_features(self, date: str = None) -> Dict:
        """
        炸板共性特征分析
        参考需求: "统计炸板股的板块分布与共性特征"
        """
        boards = self.get_broken_boards(date, limit=500)

        if not boards:
            return {"message": "今日无炸板数据"}

        total = len(boards)

        # 统计各维度分布
        time_distribution = {"09:30-10:00": 0, "10:00-11:00": 0, "11:00-11:30": 0,
                            "13:00-14:00": 0, "14:00-15:00": 0}
        type_distribution = {}
        height_distribution = {}
        re_seal_stats = {"已回封": 0, "部分回封": 0, "未回封": 0, "多次开板未回封": 0}

        total_drop = 0
        total_turnover = 0
        total_open_count = 0

        for b in boards:
            # 时间分布
            break_time = b.get("first_break_time", "10:00")
            for slot in time_distribution:
                start, end = slot.split("-")
                if start <= break_time < end:
                    time_distribution[slot] += 1
                    break

            # 类型分布
            bt = b.get("before_board_type", "未知")
            type_distribution[bt] = type_distribution.get(bt, 0) + 1

            # 高度分布
            h = f"{b.get('board_height', 1)}板"
            height_distribution[h] = height_distribution.get(h, 0) + 1

            # 回封统计
            rs = b.get("re_seal_status", "未回封")
            if rs in re_seal_stats:
                re_seal_stats[rs] += 1

            total_drop += b.get("daily_drop_pct", 0)
            total_turnover += b.get("turnover_rate", 0)
            total_open_count += b.get("open_count", 0)

        return {
            "total_broken": total,
            "avg_drop_pct": round(total_drop / total, 2),
            "avg_turnover": round(total_turnover / total, 2),
            "avg_open_count": round(total_open_count / total, 1),
            "time_distribution": time_distribution,
            "type_distribution": type_distribution,
            "height_distribution": height_distribution,
            "re_seal_distribution": re_seal_stats,
            "common_conclusion": self._generate_conclusion(total, total_drop/total, total_turnover/total),
        }

    def _generate_conclusion(self, total: int, avg_drop: float, avg_turnover: float) -> str:
        """生成炸板共性结论"""
        conclusions = []
        if avg_drop > 7:
            conclusions.append("炸板股平均跌幅较大，市场承接力弱")
        if avg_turnover > 20:
            conclusions.append("高换手率炸板集中，多为游资接力失败")
        if total > 20:
            conclusions.append("炸板家数偏多，市场情绪不稳定，控制仓位")
        if total < 5:
            conclusions.append("炸板家数极少，市场承接力强")
        if not conclusions:
            conclusions.append("炸板特征正常，无显著异常")
        return "；".join(conclusions)
