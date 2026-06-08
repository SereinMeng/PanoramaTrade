"""
数据采集调度器
统一管理所有6个板块的数据采集/计算任务的定时执行
"""
import logging
import time
import signal
from datetime import datetime
from typing import Dict, Callable

from .market_mood_collector import MarketMoodCollector
from .stock_import_collector import StockImportCollector
from .broken_board_calculator import BrokenBoardCalculator
from .sector_rotation_collector import SectorRotationCollector
from .dragon_tiger_collector import DragonTigerCollector

logger = logging.getLogger(__name__)


class DataScheduler:
    """
    数据采集调度器
    管理5个数据采集任务 (板块6自定义模板不需要采集)
    """

    def __init__(self):
        self.market_mood = MarketMoodCollector()
        self.stock_import = StockImportCollector()
        self.broken_calc = BrokenBoardCalculator()
        self.sector_rotation = SectorRotationCollector()
        self.dragon_tiger = DragonTigerCollector()

        self.running = False
        self._register_handlers()

    def _register_handlers(self):
        """注册信号处理"""
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

    def _handle_signal(self, signum, frame):
        logger.info(f"收到信号 {signum}，停止调度器...")
        self.running = False

    def collect_market_mood(self):
        """采集市场情绪数据 (板块1)"""
        try:
            logger.info("[板块1] 开始采集市场情绪数据...")
            self.market_mood.collect_and_save()
            logger.info("[板块1] 市场情绪数据采集完成")
        except Exception as e:
            logger.error(f"[板块1] 采集失败: {e}")

    def sync_stock_boards(self):
        """同步连板梯队数据 (板块2)"""
        try:
            logger.info("[板块2] 开始同步连板梯队数据...")
            result = self.stock_import.sync_all()
            logger.info(f"[板块2] 同步完成: {result}")
        except Exception as e:
            logger.error(f"[板块2] 同步失败: {e}")

    def calc_broken_boards(self):
        """计算炸板复盘数据 (板块3)"""
        try:
            logger.info("[板块3] 开始计算炸板复盘数据...")
            count = self.broken_calc.save_broken_boards()
            logger.info(f"[板块3] 炸板计算完成, {count} 条记录")
        except Exception as e:
            logger.error(f"[板块3] 计算失败: {e}")

    def collect_sector_rotation(self):
        """采集题材轮动数据 (板块4)"""
        try:
            logger.info("[板块4] 开始采集题材轮动数据...")
            self.sector_rotation.collect_and_save()
            logger.info("[板块4] 题材轮动采集完成")
        except Exception as e:
            logger.error(f"[板块4] 采集失败: {e}")

    def run_daily_jobs(self):
        """
        每日盘后批量任务
        收盘后(15:00后)自动执行所有数据采集和计算
        """
        logger.info("=" * 50)
        logger.info("执行每日盘后批量任务...")
        logger.info("=" * 50)

        jobs: list = [
            ("市场情绪", self.collect_market_mood),
            ("连板梯队", self.sync_stock_boards),
            ("炸板复盘", self.calc_broken_boards),
            ("题材轮动", self.collect_sector_rotation),
        ]

        for name, job in jobs:
            logger.info(f"--- 执行: {name} ---")
            try:
                job()
            except Exception as e:
                logger.error(f"{name} 执行失败: {e}")
            time.sleep(2)  # 任务间隔

        logger.info("每日盘后批量任务完成")

    def run_intraday(self):
        """
        盘中定时采集 (市场情绪 + 题材轮动)
        每5分钟执行一次
        """
        while self.running:
            try:
                self.collect_market_mood()
                self.collect_sector_rotation()
            except Exception as e:
                logger.error(f"盘中采集失败: {e}")

            # 等待5分钟
            for _ in range(300):
                if not self.running:
                    break
                time.sleep(1)

    def start(self, mode: str = "auto"):
        """
        启动调度器

        Args:
            mode: "auto"=自动(交易时间盘中采集,盘后全量)
                  "intraday"=仅盘中采集
                  "daily"=仅盘后全量
        """
        self.running = True
        logger.info(f"数据调度器启动 (模式: {mode})")

        if mode == "daily":
            self.run_daily_jobs()
        elif mode == "intraday":
            self.run_intraday()
        else:
            # auto模式: 盘中实时采集, 盘后全量计算
            self.run_intraday()
            self.run_daily_jobs()

    def stop(self):
        """停止调度器"""
        self.running = False
        self.stock_import.close()
        logger.info("数据调度器已停止")

    def get_status(self) -> Dict:
        """获取调度器状态"""
        from mongodb_client import db_client
        return {
            "running": self.running,
            "mongodb_connected": db_client.is_connected(),
            "collections": {
                "market_indicators": db_client.count("market_indicators"),
                "stock_boards": db_client.count("stock_boards"),
                "broken_boards": db_client.count("broken_boards"),
                "sector_data": db_client.count("sector_data"),
                "dragon_tiger_records": db_client.count("dragon_tiger_records"),
                "custom_templates": db_client.count("custom_templates"),
            }
        }
