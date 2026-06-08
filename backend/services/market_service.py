"""
板块1: 市场情绪服务
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["market_indicators"]
BOARD_COLLECTION = MONGODB_CONFIG["collections"]["stock_boards"]


class MarketService:

    def get_latest(self) -> Optional[Dict]:
        """获取最新市场情绪指标"""
        results = db_client.find(
            COLLECTION,
            sort=[("timestamp", -1)],
            limit=1
        )
        return results[0] if results else None

    def get_history(self, days: int = 7) -> List[Dict]:
        """获取历史情绪数据 (用于走势图)"""
        cutoff = int((datetime.now() - timedelta(days=days)).timestamp())
        return db_client.find(
            COLLECTION,
            query={"timestamp": {"$gte": cutoff}},
            sort=[("timestamp", 1)],
            limit=days * 288  # 每天5分钟间隔最多288条
        )

    def get_board_stats(self) -> Dict:
        """
        从连板梯队数据中获取真实的连板统计
        - 连板家数: board_height >= 2 的股票数量
        - 最高连板高度: 最大的 board_height
        """
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 统计连板数据
        pipeline = [
            {"$match": {"date": today}},
            {
                "$group": {
                    "_id": None,
                    "total_consecutive": {"$sum": {"$cond": [{"$gte": ["$board_height", 2]}, 1, 0]}},
                    "max_height": {"$max": "$board_height"},
                }
            }
        ]
        
        stats = db_client.aggregate(BOARD_COLLECTION, pipeline)
        
        if stats:
            return {
                "consecutive_board_count": stats[0].get("total_consecutive", 0),
                "max_consecutive_height": stats[0].get("max_height", 0),
            }
        
        return {"consecutive_board_count": 0, "max_consecutive_height": 0}

    def get_profit_loss_score(self) -> Dict:
        """赚钱效应/亏钱效应评分"""
        latest = self.get_latest()
        board_stats = self.get_board_stats()
        
        if not latest:
            return {"score": 0, "level": "无数据", "description": ""}

        score = latest.get("profit_loss_score", 0)
        if score >= 60:
            level, desc = "强赚钱效应", "市场情绪高涨, 涨停股溢价明显, 打板赚钱效应强"
        elif score >= 30:
            level, desc = "赚钱效应", "市场情绪偏暖, 涨停股有一定溢价, 适合参与"
        elif score >= -30:
            level, desc = "中性", "市场情绪一般, 打板有赚有亏, 注意个股选择"
        elif score >= -60:
            level, desc = "亏钱效应", "市场情绪偏冷, 炸板率高, 谨慎参与"
        else:
            level, desc = "强亏钱效应", "市场情绪冰点, 炸板率极高, 建议观望"

        return {
            "score": score,
            "level": level,
            "description": desc,
            "details": {
                "limit_up_count": latest.get("limit_up_count", 0),
                "limit_down_count": latest.get("limit_down_count", 0),
                "broken_ratio": latest.get("limit_up_broken_ratio", 0),
                "consecutive_promotion_rate": latest.get("consecutive_promotion_rate", 0),
                "yesterday_premium": latest.get("yesterday_limit_up_avg_premium", 0),
                "consecutive_board_count": board_stats.get("consecutive_board_count", 0),
                "max_consecutive_height": board_stats.get("max_consecutive_height", 0),
            }
        }

    def get_summary_cards(self) -> List[Dict]:
        """首页卡片式展示核心指标 - 市场情绪全景看板8大指标"""
        latest = self.get_latest()
        board_stats = self.get_board_stats()
        
        if not latest:
            return []

        # 获取真实的连板数据
        consecutive_count = board_stats.get("consecutive_board_count", 0)
        max_height = board_stats.get("max_consecutive_height", 0)

        return [
            {
                "title": "涨停家数",
                "value": latest.get("limit_up_count", 0),
                "unit": "家",
                "color": "#f56c6c" if latest.get("limit_up_count", 0) < 30 else "#67c23a",
                "key": "limit_up_count",
            },
            {
                "title": "跌停家数",
                "value": latest.get("limit_down_count", 0),
                "unit": "家",
                "color": "#f56c6c" if latest.get("limit_down_count", 0) > 30 else "#909399",
                "key": "limit_down_count",
            },
            {
                "title": "炸板率",
                "value": f"{latest.get('limit_up_broken_ratio', 0) * 100:.1f}",
                "unit": "%",
                "color": "#e6a23c" if latest.get("limit_up_broken_ratio", 0) > 0.3 else "#67c23a",
                "key": "limit_up_broken_ratio",
            },
            {
                "title": "连板家数",
                "value": consecutive_count,
                "unit": "家",
                "color": "#409eff",
                "key": "consecutive_board_count",
            },
            {
                "title": "最高连板高度",
                "value": max_height,
                "unit": "板",
                "color": "#409eff",
                "key": "max_consecutive_height",
            },
            {
                "title": "连板晋级率",
                "value": f"{latest.get('consecutive_promotion_rate', 0) * 100:.1f}",
                "unit": "%",
                "color": "#67c23a" if latest.get("consecutive_promotion_rate", 0) > 0.5 else "#e6a23c",
                "key": "consecutive_promotion_rate",
            },
            {
                "title": "昨日涨停溢价",
                "value": f"{latest.get('yesterday_limit_up_avg_premium', 0):.1f}",
                "unit": "%",
                "color": "#67c23a" if latest.get("yesterday_limit_up_avg_premium", 0) > 0 else "#f56c6c",
                "key": "yesterday_limit_up_avg_premium",
            },
            {
                "title": "昨日炸板跌幅",
                "value": f"{latest.get('yesterday_broken_avg_drop', 0):.1f}",
                "unit": "%",
                "color": "#f56c6c" if latest.get("yesterday_broken_avg_drop", 0) < -5 else "#e6a23c",
                "key": "yesterday_broken_avg_drop",
            },
        ]
