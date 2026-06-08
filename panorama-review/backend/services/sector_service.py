"""
板块4: 题材轮动服务
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from mongodb_client import db_client
from config import MONGODB_CONFIG

COLLECTION = MONGODB_CONFIG["collections"]["sector_data"]


class SectorService:

    def get_latest_sectors(self) -> List[Dict]:
        """获取最新题材数据"""
        results = db_client.find(
            COLLECTION,
            sort=[("collection_timestamp", -1)],
            limit=1
        )
        if results:
            return results[0].get("sectors", [])
        return []

    def get_themes_by_type(self, theme_type: str) -> List[Dict]:
        """按类型获取题材 (主线/支线/轮动)"""
        sectors = self.get_latest_sectors()
        return [s for s in sectors if s.get("theme_type") == theme_type]

    def get_main_themes(self) -> List[Dict]:
        """获取主线题材"""
        return self.get_themes_by_type("主线")

    def get_timeline(self, sector_name: str = None) -> List[Dict]:
        """
        生成题材涨停时间轴
        展示题材日内发酵→加强→分化的完整过程
        """
        sectors = self.get_latest_sectors()
        if not sectors:
            return []

        timeline = []
        for sector in sectors:
            if sector_name and sector["sector_name"] != sector_name:
                continue

            for stock in sector.get("timeline", sector.get("leading_stocks", [])):
                timeline.append({
                    "time": stock.get("first_seal_time", stock.get("time", "")),
                    "stock_code": stock.get("code", stock.get("stock_code", "")),
                    "stock_name": stock.get("name", stock.get("stock_name", "")),
                    "board_height": stock.get("board_height", 1),
                    "sector_name": sector["sector_name"],
                    "theme_type": sector.get("theme_type", ""),
                    "event_type": self._classify_event(stock, sector),
                })

        timeline.sort(key=lambda x: x["time"])
        return timeline

    def _classify_event(self, stock: Dict, sector: Dict) -> str:
        """分类事件类型: 发酵/加强/分化"""
        height = stock.get("board_height", 1)
        if height >= 3:
            return "加强"
        elif height == 1:
            return "发酵"
        return "分化"

    def get_sector_trend(self, sector_name: str, days: int = 3) -> Dict:
        """获取题材近N日趋势"""
        sectors = self.get_latest_sectors()
        target = next((s for s in sectors if s["sector_name"] == sector_name), None)

        if not target:
            return {"sector_name": sector_name, "trend": "无数据"}

        return {
            "sector_name": sector_name,
            "theme_type": target.get("theme_type", ""),
            "limit_up_count": target.get("limit_up_count", 0),
            "board_height": target.get("board_height", 0),
            "leading_stocks": target.get("leading_stocks", []),
            "capital_flow": {
                "inflow": target.get("capital_inflow", 0),
                "outflow": target.get("capital_outflow", 0),
                "net": target.get("net_capital_flow", 0),
            },
            "recent_3d_counts": target.get("recent_3d_counts", []),
            "trend": target.get("trend", "持平"),
        }

    def get_theme_ranking(self) -> List[Dict]:
        """题材强度排名"""
        sectors = self.get_latest_sectors()
        return sorted(sectors, key=lambda s: s.get("limit_up_count", 0), reverse=True)
