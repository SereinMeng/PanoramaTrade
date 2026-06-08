"""
板块4: 题材板块轮动数据采集器
基于 Sector Rotation Data 项目 (kaipanhong.com API)
位置: 桌面/Sector Rotation Data/ + PycharmProjects/Sector Rotation Data/
"""
import time
import logging
from datetime import datetime
from typing import List, Dict, Optional

import requests

from config import SECTOR_ROTATION_CONFIG, MONGODB_CONFIG
from mongodb_client import db_client

logger = logging.getLogger(__name__)


class SectorRotationCollector:
    """
    题材轮动数据采集器
    从开盘啦(kaipanhong)获取板块涨停、连板、龙头股、资金流向数据
    """

    COLLECTION = MONGODB_CONFIG["collections"]["sector_data"]

    def __init__(self):
        cfg = SECTOR_ROTATION_CONFIG
        self.url = cfg["target_url"]
        self.request_cfg = cfg["request"]
        self.interval = cfg["collection_interval_seconds"]
        self.failures_threshold = cfg["consecutive_failures_threshold"]
        self.theme_rules = cfg["theme_classification"]
        self._consecutive_failures = 0

    def _build_request(self) -> dict:
        """构建请求"""
        cfg = self.request_cfg
        return {
            "method": cfg["method"],
            "url": self.url,
            "headers": cfg["headers"],
            "data": cfg["default_params"],
            "timeout": cfg["timeout"],
        }

    def fetch(self) -> Optional[Dict]:
        """获取板块数据"""
        req = self._build_request()
        for attempt in range(self.request_cfg["max_retries"]):
            try:
                logger.info(f"获取板块数据 (第{attempt+1}次)...")
                resp = requests.post(
                    req["url"],
                    headers=req["headers"],
                    data=req["data"],
                    timeout=req["timeout"]
                )
                resp.raise_for_status()
                data = resp.json()

                if data and isinstance(data, dict):
                    self._consecutive_failures = 0
                    return data
                else:
                    logger.warning(f"API 返回无效数据")
            except requests.RequestException as e:
                logger.error(f"请求失败 ({attempt+1}/{self.request_cfg['max_retries']}): {e}")
                if attempt < self.request_cfg["max_retries"] - 1:
                    time.sleep(self.request_cfg["retry_delay"])

        self._consecutive_failures += 1
        return None

    def classify_theme(self, limit_up_count: int) -> str:
        """分类题材: 主线/支线/轮动"""
        if limit_up_count >= self.theme_rules["main_line"]:
            return "主线"
        elif limit_up_count >= self.theme_rules["side_line"]:
            return "支线"
        return "轮动"

    def parse_sectors(self, raw_data: Dict) -> List[Dict]:
        """解析板块数据"""
        sectors = []

        if isinstance(raw_data, dict):
            data_list = raw_data.get("data", raw_data.get("list", []))
            if not isinstance(data_list, list):
                data_list = []

            for item in data_list:
                if not isinstance(item, dict):
                    continue

                sector_name = item.get("name", item.get("sector_name", ""))
                limit_up_count = int(item.get("limit_up_count", item.get("zt_num", 0)))
                leading = item.get("leading_stocks", item.get("leaders", []))

                if isinstance(leading, str):
                    leading = [{"name": leading}]

                sector = {
                    "sector_name": sector_name,
                    "sector_code": item.get("code", ""),
                    "limit_up_count": limit_up_count,
                    "board_height": int(item.get("max_height", item.get("max_board", 0))),
                    "theme_type": self.classify_theme(limit_up_count),
                    "leading_stocks": leading if isinstance(leading, list) else [],
                    "capital_inflow": float(item.get("inflow", item.get("capital_in", 0))),
                    "capital_outflow": float(item.get("outflow", item.get("capital_out", 0))),
                    "net_capital_flow": float(item.get("net_flow", item.get("net_capital", 0))),
                }
                sectors.append(sector)

        # 按涨停家数排序
        sectors.sort(key=lambda s: s["limit_up_count"], reverse=True)
        return sectors

    def calculate_trends(self, sectors: List[Dict]) -> List[Dict]:
        """计算近3日趋势"""
        for sector in sectors:
            recent = db_client.find(
                self.COLLECTION,
                query={"sector_name": sector["sector_name"]},
                sort=[("collection_timestamp", -1)],
                limit=3
            )
            counts = [
                r.get("limit_up_count", 0)
                for r in recent
            ]
            sector["recent_3d_counts"] = counts

            if len(counts) >= 2:
                if counts[0] > counts[1]:
                    sector["trend"] = "加强"
                elif counts[0] < counts[1]:
                    sector["trend"] = "分化"
                else:
                    sector["trend"] = "持平"
            else:
                sector["trend"] = "首日"

        return sectors

    def collect_and_save(self) -> bool:
        """采集并保存"""
        raw = self.fetch()
        if not raw:
            logger.warning("未获取到板块数据")
            return False

        sectors = self.parse_sectors(raw)
        if not sectors:
            logger.warning("未解析到板块数据")
            return False

        sectors = self.calculate_trends(sectors)

        record = {
            "collection_id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "collection_timestamp": datetime.now(),
            "sectors": sectors,
            "total_limit_up_count": sum(s["limit_up_count"] for s in sectors),
            "data_source": "kaipanhong",
            "is_complete": True,
        }

        return db_client.insert_one(self.COLLECTION, record)

    def get_latest_sectors(self) -> List[Dict]:
        """获取最新板块数据"""
        results = db_client.find(
            self.COLLECTION,
            sort=[("collection_timestamp", -1)],
            limit=1
        )
        if results:
            return results[0].get("sectors", [])
        return []

    def get_themes_by_type(self, theme_type: str) -> List[Dict]:
        """按类型获取题材 (主线/支线/轮动)"""
        all_sectors = self.get_latest_sectors()
        return [s for s in all_sectors if s.get("theme_type") == theme_type]
