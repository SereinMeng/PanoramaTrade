"""
全景复盘系统 - 统一配置文件
合并了 市场情绪、连板梯队、炸板复盘、题材轮动、龙虎榜、自定义模板 六大板块的配置
"""
import os
import logging
from pathlib import Path

# ==================== 项目路径 ====================
PROJECT_ROOT = Path(__file__).parent.parent
BACKEND_DIR = Path(__file__).parent
LOG_DIR = BACKEND_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# ==================== MongoDB 统一配置 ====================
MONGODB_CONFIG = {
    "host": os.getenv("MONGO_HOST", "localhost"),
    "port": int(os.getenv("MONGO_PORT", 27017)),
    "uri": os.getenv("MONGO_URI", "mongodb://localhost:27017/"),
    "database": os.getenv("MONGO_DB", "panorama_review"),
    # 各板块集合名
    "collections": {
        "market_indicators": "market_indicators",       # 板块1: 市场情绪
        "stock_boards": "stock_boards",                 # 板块2: 连板梯队
        "broken_boards": "broken_boards",               # 板块3: 炸板复盘
        "sector_data": "sector_data",                   # 板块4: 题材轮动
        "dragon_tiger_records": "dragon_tiger_records",  # 板块5: 龙虎榜
        "custom_templates": "custom_templates",          # 板块6: 自定义模板
        "trading_records": "trading_records",            # 个人交易复盘
    }
}

# ==================== 板块1: 市场情绪数据采集配置 ====================
# 数据来源: xuangubao.cn API
MARKET_MOOD_CONFIG = {
    "base_url": "https://flash-api.xuangubao.cn/api/market_indicator/line",
    "timeout": 10,
    "request_interval": 1,
    "fields": {
        "limit_up_down": ["limit_up_count", "limit_down_count"],
        "rise_fall": ["rise_count", "fall_count"],
        "broken": ["limit_up_broken_count", "limit_up_broken_ratio"],
        "consecutive": ["consecutive_limit_up_count", "max_consecutive_height"],
    }
}

# ==================== 板块2: 连板梯队配置 ====================
# 数据来源: MySQL instocks 数据库同步
STOCK_IMPORT_CONFIG = {
    "mysql": {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", 3306)),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DB", "instocks"),
    },
    "table_prefixes": ["zb", "rdfx", "dting", "ztb"],
    "incremental_field": "datestamp",
    "sync_interval_minutes": 60,
}

# ==================== 板块3: 炸板复盘配置 ====================
# 基于现有数据分析计算
BROKEN_BOARD_CONFIG = {
    "broken_threshold": -5.0,          # 跌幅超过5%视为炸板
    "min_open_count": 1,               # 最少开板次数
    "analysis_dimensions": [
        "first_break_time",            # 首次炸板时间
        "peak_seal_before_break",      # 炸板前峰值封单
        "re_seal_status",              # 回封情况
        "daily_drop",                  # 日内跌幅
        "sector_distribution",         # 板块分布
    ]
}

# ==================== 板块4: 题材轮动配置 ====================
# 数据来源: kaipanhong.com API
SECTOR_ROTATION_CONFIG = {
    "target_url": "https://apphwshhq.kaipanhong.com/w1/api/index.php",
    "request": {
        "timeout": 30,
        "max_retries": 3,
        "retry_delay": 5,
        "method": "POST",
        "headers": {
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 7.1.2; SM-G977N Build/LMY48Z)",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
        },
        "default_params": {
            "a": "GetPMSL_PMLD",
            "st": "30",
            "c": "FuPanLa",
            "PhoneOSNew": "1",
            "DeviceID": "cea937ee-8c1d-38d7-8fec-1021f22fa878",
            "VerSion": "6.0.10",
            "Index": "0",
            "Red": "1",
            "apiv": "w45"
        }
    },
    "collection_interval_seconds": 300,
    "consecutive_failures_threshold": 3,
    "theme_classification": {
        "main_line": 8,       # 涨停家数 >= 8 为主线题材
        "side_line": 3,       # 涨停家数 3-7 为支线题材
        "rotating": 2,        # 涨停家数 < 3 为轮动题材
    }
}

# ==================== 板块5: 龙虎榜配置 ====================
# 数据来源: Excel/CSV 文件解析
DRAGON_TIGER_CONFIG = {
    "data_dir": BACKEND_DIR / "data" / "dragon_tiger",
    "output_dir": BACKEND_DIR / "output" / "dragon_tiger",
    "date_format": "%Y-%m-%d",
    "thematic_keywords": {
        "AI": ["人工智能", "AI", "大模型", "ChatGPT", "GPT", "AIGC", "生成式AI"],
        "算力": ["算力", "GPU", "CPU", "服务器", "数据中心", "云计算"],
        "机器人": ["机器人", "人形机器人", "工业机器人", "自动化"],
        "芯片": ["芯片", "半导体", "集成电路", "IC", "GPU", "AI芯片", "存储"],
        "新能源": ["新能源", "锂电池", "光伏", "储能", "电动车", "氢能源"],
        "医药": ["医药", "中药", "医疗器械", "生物医药", "疫苗"],
        "军工": ["军工", "国防", "航天", "航空", "船舶", "兵器"],
        "消费": ["消费", "食品", "饮料", "白酒", "家电", "纺织"],
        "金融": ["金融", "银行", "保险", "证券", "多元金融"],
        "地产": ["地产", "房地产", "建筑", "建材"],
        "化工": ["化工", "化学", "新材料", "氟化工", "磷化工"],
        "元宇宙": ["元宇宙", "VR", "AR", "虚拟现实", "游戏"],
        "数字经济": ["数字经济", "数字货币", "数据要素", "信创"],
    },
    "seat_type_keywords": {
        "机构": ["机构专用", "机构席位", "保险资金", "社保基金"],
        "量化": ["量化", "量化基金", "程序化交易"],
        "游资": ["游资", "营业部", "中信证券", "华泰证券", "国泰君安"],
    }
}

# ==================== 板块6: 自定义模板配置 ====================
CUSTOM_TEMPLATE_CONFIG = {
    "filter_options": {
        "board_height": ["首板", "2板", "3板", "4板", "5板+"],
        "market_type": ["主板", "创业板(20%)", "科创板(688)", "北交所(30)"],
        "exclude_st": True,
        "seal_time_range": ["09:30-10:00", "10:00-11:00", "11:00-11:30", "13:00-14:00", "14:00-15:00"],
        "market_cap_range": ["<20亿", "20亿-50亿", "50亿-100亿", "100亿-500亿", ">500亿"],
        "board_type": ["一字板", "T字板", "换手板", "反包板"],
    }
}

# ==================== 交易时间配置 ====================
TRADING_CONFIG = {
    "morning_start": "09:30",
    "morning_end": "11:30",
    "afternoon_start": "13:00",
    "afternoon_end": "15:00",
    "fetch_interval_minutes": 5,
}

# ==================== 日志配置 ====================
LOG_CONFIG = {
    "level": logging.INFO,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_path": str(LOG_DIR / "panorama_review.log"),
}
