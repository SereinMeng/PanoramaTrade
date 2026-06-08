"""
板块3: 炸板全分类复盘计算器 ⭐ 新建板块
基于已有数据(stock_boards)进行分析计算，识别炸板个股并做多维度统计

设计参考:
  - 参考 Market Mood 的数据采集+计算模式
  - 参考 Sector Rotation 的分类统计逻辑
  - 参考 Dragon Tiger 的多维度分析方式

核心功能:
 1. 炸板股识别: 从连板数据中识别当日曾涨停后打开的个股
 2. 炸板全维度标注: 首炸时间、峰值封单、回封情况、日内跌幅
 3. 板块分布统计: 炸板股的题材集中度分析
 4. 多维度筛选: 按封板时间/换手率/流通市值/开板次数筛选
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from config import MONGODB_CONFIG, BROKEN_BOARD_CONFIG
from mongodb_client import db_client

logger = logging.getLogger(__name__)


class BrokenBoardCalculator:
    """
    炸板复盘计算器
    从 stock_boards 集合中识别和分析炸板个股
    """

    COLLECTION = MONGODB_CONFIG["collections"]["broken_boards"]
    SOURCE_COLLECTION = MONGODB_CONFIG["collections"]["stock_boards"]

    def __init__(self):
        self.threshold = BROKEN_BOARD_CONFIG["broken_threshold"]
        self.min_open_count = BROKEN_BOARD_CONFIG["min_open_count"]
        self.dimensions = BROKEN_BOARD_CONFIG["analysis_dimensions"]

    def detect_broken_boards(self, date: str = None) -> List[Dict]:
        """
        检测当日炸板股

        炸板识别规则:
        1. 曾涨停(涨幅>=9.5%)但收盘涨幅<5% → 炸板
        2. 开板次数 >= 1 → 炸板
        3. 收盘价较涨停价回落超过5% → 炸板
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        logger.info(f"开始检测 {date} 的炸板股...")

        # 从 stock_boards 获取今日数据
        raw_boards = db_client.find(
            self.SOURCE_COLLECTION,
            query={"date": date},
            limit=500
        )

        if not raw_boards:
            logger.warning(f"日期 {date} 无涨停数据")
            return []

        broken_boards = []
        for board in raw_boards:
            change_pct = board.get("change_pct", 0)
            open_count = board.get("open_count", 0)
            seal_amount = board.get("seal_amount", 0)

            # 判定炸板条件
            is_broken = False
            break_reason = []

            # 条件1: 涨幅大幅回落 (曾触及涨停但回落)
            if 0 < change_pct < 5.0:
                is_broken = True
                break_reason.append(f"涨幅回落至{change_pct}%")

            # 条件2: 有开板记录
            if open_count >= self.min_open_count:
                is_broken = True
                break_reason.append(f"开板{open_count}次")

            # 条件3: 收盘跌停/大跌
            if change_pct < self.threshold:
                is_broken = True
                break_reason.append(f"大跌{abs(change_pct)}%")

            # 条件4: 高换手率配合价格回落(典型炸板特征)
            turnover = board.get("turnover_rate", 0)
            if turnover > 20 and change_pct < 3.0:
                is_broken = True
                break_reason.append(f"高换手率{turnover}%+涨幅{change_pct}%")

            if is_broken:
                broken = {
                    "stock_code": board.get("stock_code", ""),
                    "stock_name": board.get("stock_name", ""),
                    "date": date,
                    # 炸板核心指标 (从未涨停数据推算)
                    "first_break_time": self._estimate_first_break(board),
                    "peak_seal_before_break": seal_amount,
                    "re_seal_status": self._classify_re_seal(open_count, change_pct),
                    "re_seal_count": open_count,
                    "daily_drop_pct": max(0, 10.0 - change_pct) if change_pct > 0 else abs(change_pct),
                    "open_count": open_count,
                    # 关联信息
                    "sector_name": board.get("sector_name", ""),
                    "board_height": board.get("board_height", 1),
                    "before_board_type": board.get("board_type", ""),
                    # 交易数据
                    "turnover_rate": turnover,
                    "market_cap": board.get("market_cap", 0),
                    # 元数据
                    "break_reason": break_reason,
                    "data_source": "auto_calc",
                }
                broken_boards.append(broken)

        logger.info(f"检测到 {len(broken_boards)} 只炸板股")
        return broken_boards

    def calculate_sector_analysis(self, broken_boards: List[Dict]) -> Dict[str, Dict]:
        """
        炸板股板块分布统计
        统计每个题材的炸板情况，计算板块炸板率
        """
        sector_stats = {}
        for b in broken_boards:
            sector = b.get("sector_name", "未分类")
            if sector not in sector_stats:
                # 查询该板块当日涨停总数
                total_count = db_client.count(
                    self.SOURCE_COLLECTION,
                    {"date": b["date"], "sector_name": sector}
                )
                sector_stats[sector] = {
                    "broken_count": 0,
                    "total_count": max(total_count, 1),
                    "stocks": [],
                    "avg_drop": 0.0,
                    "board_heights": [],
                }

            stats = sector_stats[sector]
            stats["broken_count"] += 1
            stats["stocks"].append({
                "code": b["stock_code"],
                "name": b["stock_name"],
                "drop": b["daily_drop_pct"],
            })
            stats["board_heights"].append(b["board_height"])

        # 计算平均值
        for sector, stats in sector_stats.items():
            stats["broken_ratio"] = round(
                stats["broken_count"] / stats["total_count"] * 100, 1
            )
            stats["avg_drop"] = round(
                sum(s["drop"] for s in stats["stocks"]) / len(stats["stocks"]), 2
            )

        return sector_stats

    def save_broken_boards(self, date: str = None) -> int:
        """检测并保存炸板数据"""
        broken_boards = self.detect_broken_boards(date)
        if not broken_boards:
            return 0

        # 计算板块分布
        sector_stats = self.calculate_sector_analysis(broken_boards)

        # 标注是否为板块龙头
        for board in broken_boards:
            sector = board.get("sector_name", "")
            stats = sector_stats.get(sector, {})
            board["sector_broken_count"] = stats.get("broken_count", 0)
            board["sector_total_count"] = stats.get("total_count", 0)
            # 最高连板的炸板股视为龙头
            max_h = max(stats.get("board_heights", [1]), default=1)
            board["is_leader"] = board["board_height"] >= max_h

        # 删除当日旧数据
        db_client.get_collection(self.COLLECTION).delete_many({"date": date or datetime.now().strftime("%Y-%m-%d")})

        # 批量插入
        saved = db_client.insert_many(self.COLLECTION, broken_boards)
        logger.info(f"保存炸板数据: {saved} 条记录")
        return saved

    def get_broken_boards(
        self,
        date: str = None,
        sector: str = None,
        board_height: int = None,
        market_cap_min: float = None,
        market_cap_max: float = None,
        turnover_min: float = None,
        open_count_min: int = None,
    ) -> List[Dict]:
        """
        多维度炸板筛选查询

        筛选维度 (参考连板梯队筛选设计):
        - 所属题材
        - 连板高度
        - 流通市值范围
        - 换手率
        - 开板次数
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = {"date": date}
        if sector:
            query["sector_name"] = sector
        if board_height:
            query["board_height"] = board_height
        if market_cap_min or market_cap_max:
            cap_query = {}
            if market_cap_min:
                cap_query["$gte"] = market_cap_min
            if market_cap_max:
                cap_query["$lte"] = market_cap_max
            if cap_query:
                query["market_cap"] = cap_query
        if turnover_min:
            query["turnover_rate"] = {"$gte": turnover_min}
        if open_count_min:
            query["open_count"] = {"$gte": open_count_min}

        return db_client.find(
            self.COLLECTION,
            query=query,
            sort=[("daily_drop_pct", -1)],
            limit=200
        )

    def get_sector_breakdown(self, date: str = None) -> List[Dict]:
        """获取炸板板块分布统计"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        broken = db_client.find(self.COLLECTION, query={"date": date}, limit=500)
        sector_stats = self.calculate_sector_analysis(broken)

        # 转列表排序
        result = [
            {
                "sector_name": name,
                **stats,
            }
            for name, stats in sector_stats.items()
        ]
        result.sort(key=lambda x: x["broken_count"], reverse=True)
        return result

    # ==================== 辅助方法 ====================

    def _estimate_first_break(self, board: Dict) -> str:
        """估算首次炸板时间 (基于封板时间和开板次数)"""
        seal_time = board.get("first_seal_time", "10:00")
        open_count = board.get("open_count", 0)

        if open_count == 0:
            return seal_time

        # 简单估算: 开板次数越多，首炸越可能在后半程
        try:
            hour, minute = map(int, seal_time.split(":"))
            offset = min(open_count * 30, 180)  # 每次开板偏移30分钟，最多3小时
            minute += offset
            hour += minute // 60
            minute = minute % 60
            hour = min(hour, 15)
            return f"{hour:02d}:{minute:02d}"
        except (ValueError, AttributeError):
            return "10:00"

    def _classify_re_seal(self, open_count: int, change_pct: float) -> str:
        """分类回封状态"""
        if open_count == 0:
            return "未炸板"
        if change_pct >= 9.5:
            return "已回封"
        if change_pct >= 5.0:
            return "部分回封"
        if open_count >= 5:
            return "多次开板未回封"
        return "未回封"
