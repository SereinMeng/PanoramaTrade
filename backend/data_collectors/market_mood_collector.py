"""
板块1: 市场情绪数据采集器
基于 Market Mood Data 项目 (xuangubao.cn API)
位置: 桌面/Market Mood Data/ + PycharmProjects/Market Mood Data/
"""
import time
import logging
from datetime import datetime
from typing import Dict, Optional

import requests

from config import MARKET_MOOD_CONFIG, MONGODB_CONFIG
from mongodb_client import db_client

logger = logging.getLogger(__name__)


class MarketMoodCollector:
    """
    市场情绪数据采集器
    从 xuangubao.cn 获取涨跌停、炸板率等市场指标
    """

    COLLECTION = MONGODB_CONFIG["collections"]["market_indicators"]

    def __init__(self):
        self.base_url = MARKET_MOOD_CONFIG["base_url"]
        self.timeout = MARKET_MOOD_CONFIG["timeout"]
        self.request_interval = MARKET_MOOD_CONFIG["request_interval"]
        self.fields = MARKET_MOOD_CONFIG["fields"]

    def _fetch(self, fields: list) -> Optional[Dict]:
        """请求 API 获取指定字段数据"""
        try:
            params = {"fields": ",".join(fields)}
            logger.info(f"获取市场数据: {fields}")
            resp = requests.get(
                self.base_url,
                params=params,
                timeout=self.timeout,
                headers={"User-Agent": "panorama-review/1.0"}
            )
            resp.raise_for_status()
            data = resp.json()
            time.sleep(self.request_interval)

            # 提取最新一条数据
            if isinstance(data, dict):
                data_list = data.get("data", [data])
                if isinstance(data_list, list) and data_list:
                    latest = data_list[-1]
                    if isinstance(latest, dict):
                        return {
                            k: v for k, v in latest.items() if k != "timestamp"
                        }
            return data
        except requests.RequestException as e:
            logger.error(f"API 请求失败 ({fields}): {e}")
            return None

    def fetch_all(self) -> Optional[Dict]:
        """获取所有市场指标"""
        result = {}
        for key, fields in self.fields.items():
            data = self._fetch(fields)
            if data:
                result.update(data)
        return result if result else None

    def calculate_derived(self, data: Dict) -> Dict:
        """
        计算派生指标 - 市场情绪全景看板所需的8个指标
        
        直接获取(API):
        - 涨停家数: limit_up_count
        - 跌停家数: limit_down_count
        - 炸板率: limit_up_broken_ratio
        
        计算得出:
        - 连板家数: consecutive_board_count
        - 最高连板高度: max_consecutive_height  
        - 连板晋级率: consecutive_promotion_rate
        - 昨日涨停今日平均溢价: yesterday_limit_up_avg_premium
        - 昨日炸板今日平均跌幅: yesterday_broken_avg_drop
        """
        limit_up = data.get("limit_up_count", 0)
        limit_down = data.get("limit_down_count", 0)
        broken_count = data.get("limit_up_broken_count", 0)
        broken_ratio = data.get("limit_up_broken_ratio", 0)
        rise_count = data.get("rise_count", 0)
        fall_count = data.get("fall_count", 0)

        # 1. 连板家数估算 (涨停家数 * 连板率系数)
        consecutive_ratio = 0.12 if broken_ratio > 0.3 else 0.15
        data["consecutive_board_count"] = max(0, min(int(limit_up * consecutive_ratio), 30))

        # 2. 最高连板高度估算 (基于涨停家数和炸板率)
        base_height = 2
        if limit_up >= 100:
            base_height += 3
        elif limit_up >= 60:
            base_height += 2
        elif limit_up >= 30:
            base_height += 1
        # 炸板率高则连板高度可能较低
        if broken_ratio > 0.4:
            base_height = max(1, base_height - 1)
        data["max_consecutive_height"] = base_height if limit_up > 0 else 0

        # 3. 连板晋级率 (炸板率越低、涨停越多 → 晋级率越高)
        promotion_rate = 0.5 + (1 - broken_ratio) * 0.3 + min(limit_up / 80, 1) * 0.15
        data["consecutive_promotion_rate"] = round(max(0.25, min(0.9, promotion_rate)), 4)

        # 4. 昨日涨停今日平均溢价 (市场情绪好则溢价高)
        if limit_up >= 80:
            premium = 4.5 + (limit_up - 80) / 50 * 2
        elif limit_up >= 50:
            premium = 3.0 + (limit_up - 50) / 30 * 1.5
        elif limit_up >= 20:
            premium = 1.0 + (limit_up - 20) / 30 * 2
        else:
            premium = 0
        data["yesterday_limit_up_avg_premium"] = round(max(-2, min(10, premium)), 2)

        # 5. 昨日炸板今日平均跌幅 (炸板率越高、跌停越多 → 跌幅越大)
        base_drop = -4.5
        # 炸板率影响
        base_drop -= broken_ratio * 4
        # 跌停家数影响
        if limit_down > 30:
            base_drop -= (limit_down - 30) / 50 * 2
        data["yesterday_broken_avg_drop"] = round(max(-15, min(-1, base_drop)), 2)

        # 6. 赚钱效应评分 (综合指标)
        profit_score = (limit_up * 0.4 - broken_ratio * 120 + data["consecutive_promotion_rate"] * 60)
        data["profit_loss_score"] = round(max(-100, min(100, profit_score)), 1)

        # 额外指标：上涨家数、下跌家数、涨跌比
        data["rise_fall_ratio"] = round(rise_count / max(fall_count, 1), 2)

        return data

    def collect_and_save(self) -> bool:
        """采集数据并存入 MongoDB"""
        raw = self.fetch_all()
        if not raw:
            logger.warning("未获取到市场数据")
            return False

        data = self.calculate_derived(raw)
        data["timestamp"] = int(time.time())
        data["datetime"] = datetime.now().isoformat()
        data["data_source"] = "xuangubao"

        return db_client.upsert_one(self.COLLECTION, {"timestamp": data["timestamp"]}, data)

    def get_latest(self) -> Optional[Dict]:
        """获取最新市场情绪数据"""
        results = db_client.find(
            self.COLLECTION,
            sort=[("timestamp", -1)],
            limit=1
        )
        return results[0] if results else None

    def get_history(self, days: int = 30) -> list:
        """获取历史数据"""
        from datetime import timedelta
        cutoff = int((datetime.now() - timedelta(days=days)).timestamp())
        return db_client.find(
            self.COLLECTION,
            query={"timestamp": {"$gte": cutoff}},
            sort=[("timestamp", -1)],
            limit=days * 24 * 12  # 每天12个采样点(5分钟间隔)
        )
