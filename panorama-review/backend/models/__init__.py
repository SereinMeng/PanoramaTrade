"""
数据模型 - 6大板块 MongoDB 文档结构定义
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field, asdict
from bson import ObjectId


# ==================== 板块1: 市场情绪 ====================

@dataclass
class MarketIndicator:
    """市场情绪指标"""
    timestamp: int                          # UNIX时间戳
    datetime: str                           # ISO时间字符串
    # 基础数据 (来自 xuangubao API)
    limit_up_count: int = 0                 # 涨停家数
    limit_down_count: int = 0              # 跌停家数
    rise_count: int = 0                     # 上涨家数
    fall_count: int = 0                     # 下跌家数
    limit_up_broken_count: int = 0         # 炸板家数
    limit_up_broken_ratio: float = 0.0     # 炸板率
    # 计算派生指标
    consecutive_board_count: int = 0       # 连板家数 (计算)
    max_consecutive_height: int = 0        # 最高连板高度 (计算)
    consecutive_promotion_rate: float = 0.0    # 连板晋级率 (计算)
    yesterday_limit_up_avg_premium: float = 0.0  # 昨日涨停今日平均溢价 (计算)
    yesterday_broken_avg_drop: float = 0.0      # 昨日炸板今日平均跌幅 (计算)
    # 赚钱效应/亏钱效应量化评分 (-100 ~ 100)
    profit_loss_score: float = 0.0
    # 元数据
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 板块2: 连板梯队 ====================

@dataclass
class StockBoard:
    """连板个股信息"""
    stock_code: str                         # 股票代码
    stock_name: str                         # 股票名称
    date: str                               # 日期 YYYY-MM-DD
    board_height: int = 1                   # 连板高度 (1=首板, 2=2板...)
    board_type: str = "换手板"              # 涨停类型: 一字板/T字板/换手板/反包板
    sector_name: str = ""                   # 所属题材
    sector_name_2: str = ""                 # 次要题材
    # 封板信息
    first_seal_time: str = ""               # 首次涨停时间 HH:MM
    last_seal_time: str = ""                # 最后封板时间 HH:MM
    seal_amount: float = 0.0               # 封单金额 (万元)
    seal_ratio: float = 0.0                # 封单强度 (封单/流通市值)
    open_count: int = 0                     # 开板次数
    # 交易数据
    current_price: float = 0.0             # 当前价格
    change_pct: float = 0.0                # 涨跌幅
    turnover_rate: float = 0.0             # 换手率
    market_cap: float = 0.0                # 流通市值 (亿元)
    volume: float = 0.0                    # 成交量 (万手)
    # 其他
    is_st: bool = False                     # 是否ST
    market_type: str = "主板"               # 板块类型: 主板/创业板/科创板/北交所
    data_source: str = "mysql_sync"        # 数据来源
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 板块3: 炸板复盘 ====================

@dataclass
class BrokenBoard:
    """炸板股信息"""
    stock_code: str
    stock_name: str
    date: str
    # 炸板核心数据
    first_break_time: str = ""              # 首次炸板时间 HH:MM
    peak_seal_before_break: float = 0.0    # 炸板前峰值封单 (万元)
    re_seal_status: str = "未回封"          # 回封情况: 已回封/未回封/多次回封
    re_seal_count: int = 0                  # 回封次数
    daily_drop_pct: float = 0.0            # 日内炸板跌幅 %
    open_count: int = 0                     # 开板次数
    # 关联信息
    sector_name: str = ""                   # 所属题材
    board_height: int = 1                   # 炸板前连板高度
    before_board_type: str = ""             # 炸板前涨停类型
    # 交易数据
    turnover_rate: float = 0.0             # 换手率
    market_cap: float = 0.0                # 流通市值 (亿元)
    # 分析指标
    sector_broken_count: int = 0            # 同板块炸板家数
    sector_total_count: int = 0             # 同板块涨停总数
    is_leader: bool = False                 # 是否为板块龙头
    # 元数据
    data_source: str = "auto_calc"
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 板块4: 题材轮动 ====================

@dataclass
class SectorInfo:
    """题材板块信息"""
    sector_name: str                        # 板块名称
    sector_code: str = ""                   # 板块代码
    theme_type: str = "轮动"                # 主线/支线/轮动
    # 统计数据
    limit_up_count: int = 0                 # 板块内涨停家数
    board_height: int = 0                   # 最高连板高度
    leading_stocks: List[Dict] = field(default_factory=list)  # 龙头股
    capital_inflow: float = 0.0             # 资金流入 (万元)
    capital_outflow: float = 0.0            # 资金流出 (万元)
    net_capital_flow: float = 0.0           # 资金净流入
    # 近3日趋势
    recent_3d_counts: List[int] = field(default_factory=list)  # 近3日涨停家数
    trend: str = "持平"                     # 趋势: 加强/分化/持平
    # 涨停时间轴
    timeline: List[Dict] = field(default_factory=list)  # [{time, stock_code, stock_name, board_height}]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class SectorCollectionRecord:
    """题材采集记录"""
    collection_id: str
    collection_timestamp: datetime
    sectors: List[Dict] = field(default_factory=list)
    total_limit_up_count: int = 0
    limit_up_changes: List[Dict] = field(default_factory=list)
    data_source: str = "kaipanhong"
    is_complete: bool = True
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 板块5: 龙虎榜 ====================

@dataclass
class DragonTigerRecord:
    """龙虎榜记录"""
    stock_code: str
    stock_name: str
    trade_date: str                         # 交易日期 YYYY-MM-DD
    # 席位信息
    seat_name: str                          # 席位名称
    seat_type: str = ""                     # 机构/量化/游资
    # 买卖数据
    buy_amount: float = 0.0                # 买入金额 (万元)
    sell_amount: float = 0.0               # 卖出金额 (万元)
    net_amount: float = 0.0                # 净买入 (万元)
    # 关联信息
    themes: List[str] = field(default_factory=list)   # 关联题材
    continuous_limit_count: int = 0         # 连续涨停数
    is_limit_up: bool = False               # 是否涨停
    # 历史统计
    seat_history_premium: float = 0.0       # 该席位历史次日溢价率
    seat_history_win_rate: float = 0.0      # 该席位历史胜率
    # 元数据
    data_source: str = "excel_import"
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class DragonTigerAnalysis:
    """龙虎榜分析结果"""
    date: str
    total_records: int = 0
    seat_statistics: List[Dict] = field(default_factory=list)
    theme_statistics: List[Dict] = field(default_factory=list)
    hot_sectors: List[Dict] = field(default_factory=list)
    capital_flow_summary: Dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 板块6: 自定义模板 ====================

@dataclass
class CustomTemplate:
    """自定义复盘模板"""
    template_name: str
    user_id: str = "default"
    # 筛选条件
    filter_board_height: List[str] = field(default_factory=list)     # 连板高度筛选
    filter_market_type: List[str] = field(default_factory=list)      # 板块类型筛选
    filter_sectors: List[str] = field(default_factory=list)          # 题材筛选
    filter_board_type: List[str] = field(default_factory=list)       # 涨停类型筛选
    filter_seal_time_range: List[str] = field(default_factory=list)  # 封板时间筛选
    filter_market_cap_range: str = ""                                # 市值范围
    exclude_st: bool = True                                          # 排除ST
    # 显示模块
    enabled_modules: List[str] = field(default_factory=lambda: [
        "market_mood", "board_hierarchy", "broken_board",
        "sector_rotation", "dragon_tiger"
    ])
    # 排序
    sort_field: str = "board_height"
    sort_order: str = "desc"
    # 元数据
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)


# ==================== 个人交易复盘 ====================

@dataclass
class TradingRecord:
    """个人交易记录"""
    trade_date: str                         # 交易日期
    stock_code: str                         # 股票代码
    stock_name: str                         # 股票名称
    trade_type: str = "买入"                # 买入/卖出
    trade_time: str = ""                    # 交易时间
    price: float = 0.0                      # 成交价格
    quantity: int = 0                       # 成交数量
    amount: float = 0.0                     # 成交金额
    profit_loss: float = 0.0               # 盈亏金额
    fee: float = 0.0                        # 手续费
    is_board_trade: bool = False            # 是否打板交易
    board_height: int = 0                   # 买入时的连板高度
    broker: str = ""                        # 券商来源
    # 复盘记录
    buy_reason: str = ""                    # 买入逻辑
    sell_reason: str = ""                   # 卖出逻辑
    review_notes: str = ""                  # 复盘笔记
    is_correct: Optional[bool] = None       # 操作是否正确
    tags: List[str] = field(default_factory=list)  # 标签
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return asdict(self)
