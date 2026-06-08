"""
板块5: 龙虎榜服务
"""
from datetime import datetime, date
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["dragon_tiger_records"]


class DragonTigerService:

    def get_records_by_date(self, trade_date: str = None) -> List[Dict]:
        """按日期获取龙虎榜记录"""
        if trade_date is None:
            trade_date = datetime.now().strftime("%Y-%m-%d")
        return db_client.find(
            COLLECTION,
            query={"trade_date": trade_date},
            limit=500
        )

    def get_stock_detail(self, stock_code: str, trade_date: str = None) -> List[Dict]:
        """获取个股龙虎榜详情 (各席位买卖情况)"""
        if trade_date is None:
            trade_date = datetime.now().strftime("%Y-%m-%d")
        return db_client.find(
            COLLECTION,
            query={"stock_code": stock_code, "trade_date": trade_date},
            limit=50
        )

    def get_seat_statistics(self, trade_date: str = None) -> List[Dict]:
        """席位统计"""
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
                }
            },
            {"$sort": {"net_amount": -1}},
            {"$limit": 50},
        ])
        return db_client.aggregate(COLLECTION, pipeline)

    def get_seat_ranking(self, seat_type: str = None, trade_date: str = None) -> List[Dict]:
        """席位排名 (可选按席位类型筛选)"""
        stats = self.get_seat_statistics(trade_date)
        if seat_type:
            stats = [s for s in stats if s["_id"]["seat_type"] == seat_type]
        return stats

    def get_theme_statistics(self, trade_date: str = None) -> List[Dict]:
        """题材统计 (龙虎榜维度)"""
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
                }
            },
            {"$addFields": {"stock_count": {"$size": "$stock_count"}}},
            {"$sort": {"net_amount": -1}},
            {"$limit": 20},
        ])
        return db_client.aggregate(COLLECTION, pipeline)

    def get_seat_joint_buy(self, trade_date: str = None) -> List[Dict]:
        """
        席位联动买入分析
        查找多个席位同时买入的个股
        """
        if trade_date is None:
            trade_date = datetime.now().strftime("%Y-%m-%d")

        pipeline = [
            {"$match": {"trade_date": trade_date, "net_amount": {"$gt": 0}}},
            {
                "$group": {
                    "_id": "$stock_code",
                    "stock_name": {"$first": "$stock_name"},
                    "seat_count": {"$sum": 1},
                    "total_net_buy": {"$sum": "$net_amount"},
                    "seats": {"$push": {"name": "$seat_name", "type": "$seat_type", "net": "$net_amount"}},
                }
            },
            {"$match": {"seat_count": {"$gte": 2}}},
            {"$sort": {"total_net_buy": -1}},
            {"$limit": 30},
        ]
        return db_client.aggregate(COLLECTION, pipeline)

    def get_capital_flow_summary(self, trade_date: str = None) -> Dict:
        """资金流向汇总"""
        if trade_date is None:
            trade_date = datetime.now().strftime("%Y-%m-%d")

        pipeline = [
            {"$match": {"trade_date": trade_date}},
            {
                "$group": {
                    "_id": None,
                    "total_buy": {"$sum": "$buy_amount"},
                    "total_sell": {"$sum": "$sell_amount"},
                    "net_flow": {"$sum": "$net_amount"},
                    "institutional_net": {
                        "$sum": {
                            "$cond": [{"$eq": ["$seat_type", "机构"]}, "$net_amount", 0]
                        }
                    },
                    "quantitative_net": {
                        "$sum": {
                            "$cond": [{"$eq": ["$seat_type", "量化"]}, "$net_amount", 0]
                        }
                    },
                    "retail_net": {
                        "$sum": {
                            "$cond": [{"$eq": ["$seat_type", "游资"]}, "$net_amount", 0]
                        }
                    },
                }
            }
        ]
        results = db_client.aggregate(COLLECTION, pipeline)
        if results:
            summary = results[0]
            total = abs(summary["total_buy"]) + abs(summary["total_sell"])
            return {
                "total_buy": summary["total_buy"],
                "total_sell": summary["total_sell"],
                "net_flow": summary["net_flow"],
                "institutional_net": summary["institutional_net"],
                "quantitative_net": summary["quantitative_net"],
                "retail_net": summary["retail_net"],
                "flow_direction": "净流入" if summary["net_flow"] > 0 else "净流出",
            }
        return {}
