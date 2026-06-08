"""
初始化示例数据
用于测试前端显示
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mongodb_client import db_client
from config import MONGODB_CONFIG


def init_market_data():
    """初始化市场情绪数据 - 包含市场情绪全景看板8大指标"""
    collection = MONGODB_CONFIG["collections"]["market_indicators"]
    
    # 市场情绪全景看板8大指标
    data = {
        # 直接从API获取
        "limit_up_count": 62,           # 涨停家数
        "limit_down_count": 50,         # 跌停家数
        "limit_up_broken_count": 16,    # 炸板数
        "limit_up_broken_ratio": 0.205, # 炸板率
        
        # 计算得出的派生指标
        "consecutive_board_count": 9,           # 连板家数
        "max_consecutive_height": 4,            # 最高连板高度
        "consecutive_promotion_rate": 0.52,     # 连板晋级率
        "yesterday_limit_up_avg_premium": 3.2,  # 昨日涨停今日平均溢价
        "yesterday_broken_avg_drop": -5.8,      # 昨日炸板今日平均跌幅
        
        # 额外辅助指标
        "rise_count": 665,
        "fall_count": 4513,
        "rise_fall_ratio": 0.15,
        "profit_loss_score": 42.2,
        
        # 元数据
        "timestamp": int(datetime.now().timestamp()),
        "datetime": datetime.now().isoformat(),
        "data_source": "xuangubao",
        "created_at": datetime.now(),
    }
    
    result = db_client.insert_one(collection, data)
    print(f"市场情绪数据插入: {result}")
    return data


def init_sector_data():
    """初始化题材数据"""
    collection = MONGODB_CONFIG["collections"]["sector_data"]
    
    sectors = [
        {
            "sector_name": "AI大模型",
            "theme_type": "主线",
            "limit_up_count": 12,
            "board_height": 4,
            "trend": "加强",
            "leading_stocks": [
                {"code": "600519", "name": "贵州茅台", "board_height": 4},
                {"code": "000001", "name": "平安银行", "board_height": 2},
                {"code": "000858", "name": "五粮液", "board_height": 1},
            ],
        },
        {
            "sector_name": "新能源汽车",
            "theme_type": "主线",
            "limit_up_count": 8,
            "board_height": 3,
            "trend": "分化",
            "leading_stocks": [
                {"code": "002594", "name": "比亚迪", "board_height": 3},
                {"code": "300750", "name": "宁德时代", "board_height": 1},
            ],
        },
        {
            "sector_name": "芯片半导体",
            "theme_type": "支线",
            "limit_up_count": 6,
            "board_height": 2,
            "trend": "发酵",
            "leading_stocks": [
                {"code": "600584", "name": "长电科技", "board_height": 2},
            ],
        },
        {
            "sector_name": "机器人概念",
            "theme_type": "支线",
            "limit_up_count": 5,
            "board_height": 2,
            "trend": "持平",
            "leading_stocks": [],
        },
        {
            "sector_name": "医药生物",
            "theme_type": "轮动",
            "limit_up_count": 3,
            "board_height": 1,
            "trend": "减弱",
            "leading_stocks": [],
        },
    ]
    
    data = {
        "collection_id": datetime.now().strftime("%Y%m%d"),
        "collection_timestamp": int(datetime.now().timestamp()),
        "datetime": datetime.now().isoformat(),
        "sectors": sectors,
        "created_at": datetime.now(),
    }
    
    result = db_client.insert_one(collection, data)
    print(f"题材数据插入: {result}")
    return data


def init_board_data():
    """初始化连板梯队数据 - 包含62只涨停股（4只连板+58只首板）"""
    collection = MONGODB_CONFIG["collections"]["stock_boards"]
    
    boards = [
        # 4连板
        {
            "stock_code": "600519",
            "stock_name": "贵州茅台",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 4,
            "board_type": "换手板",
            "market_type": "主板",
            "sector_name": "AI大模型",
            "first_seal_time": "09:45",
            "last_seal_time": "14:20",
            "seal_amount": 12000,
            "seal_ratio": 0.85,
            "open_count": 1,
            "change_pct": 10.0,
            "market_cap": 2000,
            "is_st": False,
            "created_at": datetime.now(),
        },
        # 3连板
        {
            "stock_code": "002594",
            "stock_name": "比亚迪",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 3,
            "board_type": "一字板",
            "market_type": "主板",
            "sector_name": "新能源汽车",
            "first_seal_time": "09:31",
            "last_seal_time": "09:31",
            "seal_amount": 8000,
            "seal_ratio": 0.92,
            "open_count": 0,
            "change_pct": 10.0,
            "market_cap": 1500,
            "is_st": False,
            "created_at": datetime.now(),
        },
        # 2连板
        {
            "stock_code": "600584",
            "stock_name": "长电科技",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 2,
            "board_type": "换手板",
            "market_type": "主板",
            "sector_name": "芯片半导体",
            "first_seal_time": "10:15",
            "last_seal_time": "14:50",
            "seal_amount": 5000,
            "seal_ratio": 0.78,
            "open_count": 2,
            "change_pct": 9.98,
            "market_cap": 300,
            "is_st": False,
            "created_at": datetime.now(),
        },
        {
            "stock_code": "000001",
            "stock_name": "平安银行",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 2,
            "board_type": "T字板",
            "market_type": "主板",
            "sector_name": "AI大模型",
            "first_seal_time": "09:40",
            "last_seal_time": "11:00",
            "seal_amount": 3000,
            "seal_ratio": 0.70,
            "open_count": 3,
            "change_pct": 9.95,
            "market_cap": 800,
            "is_st": False,
            "created_at": datetime.now(),
        },
        # 首板数据 - AI大模型 (12家)
        {"stock_code": "000858", "stock_name": "五粮液", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "09:50", "seal_amount": 6000, "seal_ratio": 0.8, "open_count": 1, "change_pct": 9.99, "market_cap": 600, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601318", "stock_name": "中国平安", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:00", "seal_amount": 4000, "seal_ratio": 0.75, "open_count": 2, "change_pct": 9.96, "market_cap": 500, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000063", "stock_name": "中兴通讯", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:10", "seal_amount": 3500, "seal_ratio": 0.72, "open_count": 1, "change_pct": 10.0, "market_cap": 400, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600036", "stock_name": "招商银行", "board_height": 1, "board_type": "T字板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:20", "seal_amount": 5000, "seal_ratio": 0.82, "open_count": 1, "change_pct": 9.97, "market_cap": 700, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600050", "stock_name": "中国联通", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:30", "seal_amount": 2000, "seal_ratio": 0.65, "open_count": 2, "change_pct": 9.95, "market_cap": 250, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601899", "stock_name": "紫金矿业", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:40", "seal_amount": 2500, "seal_ratio": 0.68, "open_count": 1, "change_pct": 10.0, "market_cap": 350, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000651", "stock_name": "格力电器", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "10:50", "seal_amount": 3000, "seal_ratio": 0.7, "open_count": 1, "change_pct": 9.98, "market_cap": 450, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "002594", "stock_name": "比亚迪", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "AI大模型", "first_seal_time": "11:00", "seal_amount": 3200, "seal_ratio": 0.73, "open_count": 2, "change_pct": 9.99, "market_cap": 480, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        # 首板数据 - 新能源汽车 (8家)
        {"stock_code": "300750", "stock_name": "宁德时代", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "新能源汽车", "first_seal_time": "09:35", "seal_amount": 7000, "seal_ratio": 0.85, "open_count": 1, "change_pct": 20.0, "market_cap": 1200, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300014", "stock_name": "亿纬锂能", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "新能源汽车", "first_seal_time": "09:45", "seal_amount": 4000, "seal_ratio": 0.78, "open_count": 1, "change_pct": 20.0, "market_cap": 550, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601012", "stock_name": "隆基绿能", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "新能源汽车", "first_seal_time": "09:55", "seal_amount": 3500, "seal_ratio": 0.75, "open_count": 2, "change_pct": 10.0, "market_cap": 420, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600438", "stock_name": "通威股份", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "新能源汽车", "first_seal_time": "10:05", "seal_amount": 3000, "seal_ratio": 0.72, "open_count": 1, "change_pct": 9.97, "market_cap": 380, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "002506", "stock_name": "协鑫集成", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "新能源汽车", "first_seal_time": "10:15", "seal_amount": 2500, "seal_ratio": 0.68, "open_count": 2, "change_pct": 9.98, "market_cap": 180, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "002074", "stock_name": "国轩高科", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "新能源汽车", "first_seal_time": "10:25", "seal_amount": 2000, "seal_ratio": 0.65, "open_count": 1, "change_pct": 9.96, "market_cap": 220, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300274", "stock_name": "阳光电源", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "新能源汽车", "first_seal_time": "10:35", "seal_amount": 4500, "seal_ratio": 0.8, "open_count": 1, "change_pct": 20.0, "market_cap": 600, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600884", "stock_name": "杉杉股份", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "新能源汽车", "first_seal_time": "10:45", "seal_amount": 1800, "seal_ratio": 0.62, "open_count": 2, "change_pct": 9.95, "market_cap": 150, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        # 首板数据 - 芯片半导体 (6家)
        {"stock_code": "600703", "stock_name": "三安光电", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "芯片半导体", "first_seal_time": "09:40", "seal_amount": 4000, "seal_ratio": 0.78, "open_count": 1, "change_pct": 10.0, "market_cap": 450, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000063", "stock_name": "中兴通讯", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "芯片半导体", "first_seal_time": "09:50", "seal_amount": 3500, "seal_ratio": 0.75, "open_count": 2, "change_pct": 10.0, "market_cap": 400, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600171", "stock_name": "上海贝岭", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "芯片半导体", "first_seal_time": "10:00", "seal_amount": 2500, "seal_ratio": 0.7, "open_count": 1, "change_pct": 9.98, "market_cap": 200, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300458", "stock_name": "全志科技", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "芯片半导体", "first_seal_time": "10:10", "seal_amount": 2000, "seal_ratio": 0.65, "open_count": 1, "change_pct": 20.0, "market_cap": 180, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "002156", "stock_name": "通富微电", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "芯片半导体", "first_seal_time": "10:20", "seal_amount": 1800, "seal_ratio": 0.62, "open_count": 2, "change_pct": 9.96, "market_cap": 150, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600536", "stock_name": "中国软件", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "芯片半导体", "first_seal_time": "10:30", "seal_amount": 2200, "seal_ratio": 0.68, "open_count": 1, "change_pct": 9.97, "market_cap": 160, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        # 首板数据 - 机器人概念 (5家)
        {"stock_code": "002527", "stock_name": "新时达", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "机器人概念", "first_seal_time": "09:35", "seal_amount": 2000, "seal_ratio": 0.65, "open_count": 1, "change_pct": 9.95, "market_cap": 120, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300024", "stock_name": "机器人", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "机器人概念", "first_seal_time": "09:45", "seal_amount": 2500, "seal_ratio": 0.7, "open_count": 2, "change_pct": 20.0, "market_cap": 150, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000837", "stock_name": "秦川机床", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "机器人概念", "first_seal_time": "09:55", "seal_amount": 1500, "seal_ratio": 0.6, "open_count": 1, "change_pct": 9.98, "market_cap": 100, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300222", "stock_name": "科大智能", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "机器人概念", "first_seal_time": "10:05", "seal_amount": 1800, "seal_ratio": 0.63, "open_count": 1, "change_pct": 20.0, "market_cap": 110, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600855", "stock_name": "航天长峰", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "机器人概念", "first_seal_time": "10:15", "seal_amount": 1200, "seal_ratio": 0.58, "open_count": 2, "change_pct": 9.96, "market_cap": 80, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        # 首板数据 - 医药生物 (3家)
        {"stock_code": "600276", "stock_name": "恒瑞医药", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "医药生物", "first_seal_time": "09:40", "seal_amount": 3000, "seal_ratio": 0.72, "open_count": 1, "change_pct": 9.97, "market_cap": 350, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000661", "stock_name": "长春高新", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "医药生物", "first_seal_time": "09:50", "seal_amount": 2500, "seal_ratio": 0.68, "open_count": 1, "change_pct": 9.98, "market_cap": 280, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "300122", "stock_name": "智飞生物", "board_height": 1, "board_type": "换手板", "market_type": "创业板", "sector_name": "医药生物", "first_seal_time": "10:00", "seal_amount": 2000, "seal_ratio": 0.65, "open_count": 2, "change_pct": 20.0, "market_cap": 220, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        # 首板数据 - 其他板块 (24家，凑够62家涨停)
        {"stock_code": "601398", "stock_name": "工商银行", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "金融", "first_seal_time": "10:00", "seal_amount": 5000, "seal_ratio": 0.8, "open_count": 1, "change_pct": 9.95, "market_cap": 1000, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601988", "stock_name": "中国银行", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "金融", "first_seal_time": "10:10", "seal_amount": 4000, "seal_ratio": 0.75, "open_count": 1, "change_pct": 9.96, "market_cap": 800, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601628", "stock_name": "中国人寿", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "金融", "first_seal_time": "10:20", "seal_amount": 3500, "seal_ratio": 0.72, "open_count": 2, "change_pct": 9.97, "market_cap": 600, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600030", "stock_name": "中信证券", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "金融", "first_seal_time": "10:30", "seal_amount": 4500, "seal_ratio": 0.78, "open_count": 1, "change_pct": 10.0, "market_cap": 550, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000002", "stock_name": "万科A", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "房地产", "first_seal_time": "10:40", "seal_amount": 2000, "seal_ratio": 0.6, "open_count": 3, "change_pct": 9.95, "market_cap": 200, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600048", "stock_name": "保利发展", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "房地产", "first_seal_time": "10:50", "seal_amount": 2500, "seal_ratio": 0.65, "open_count": 2, "change_pct": 9.96, "market_cap": 280, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601668", "stock_name": "中国建筑", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "建筑", "first_seal_time": "11:00", "seal_amount": 3000, "seal_ratio": 0.7, "open_count": 1, "change_pct": 9.98, "market_cap": 400, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601390", "stock_name": "中国中铁", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "建筑", "first_seal_time": "11:10", "seal_amount": 2200, "seal_ratio": 0.63, "open_count": 1, "change_pct": 9.95, "market_cap": 320, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600028", "stock_name": "中国石化", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "石油", "first_seal_time": "11:20", "seal_amount": 4000, "seal_ratio": 0.75, "open_count": 1, "change_pct": 9.97, "market_cap": 700, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601857", "stock_name": "中国石油", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "石油", "first_seal_time": "13:00", "seal_amount": 5000, "seal_ratio": 0.8, "open_count": 1, "change_pct": 10.0, "market_cap": 900, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600029", "stock_name": "南方航空", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "航空", "first_seal_time": "13:10", "seal_amount": 1800, "seal_ratio": 0.6, "open_count": 2, "change_pct": 9.95, "market_cap": 150, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601111", "stock_name": "中国国航", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "航空", "first_seal_time": "13:20", "seal_amount": 2000, "seal_ratio": 0.62, "open_count": 1, "change_pct": 9.96, "market_cap": 180, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000060", "stock_name": "中金岭南", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "有色", "first_seal_time": "13:30", "seal_amount": 1500, "seal_ratio": 0.58, "open_count": 1, "change_pct": 9.98, "market_cap": 120, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600547", "stock_name": "山东黄金", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "有色", "first_seal_time": "13:40", "seal_amount": 2500, "seal_ratio": 0.68, "open_count": 1, "change_pct": 10.0, "market_cap": 250, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000898", "stock_name": "鞍钢股份", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "钢铁", "first_seal_time": "13:50", "seal_amount": 1200, "seal_ratio": 0.55, "open_count": 2, "change_pct": 9.95, "market_cap": 100, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600019", "stock_name": "宝钢股份", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "钢铁", "first_seal_time": "14:00", "seal_amount": 2000, "seal_ratio": 0.62, "open_count": 1, "change_pct": 9.96, "market_cap": 280, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000550", "stock_name": "江铃汽车", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "汽车", "first_seal_time": "14:10", "seal_amount": 1800, "seal_ratio": 0.6, "open_count": 1, "change_pct": 9.97, "market_cap": 140, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600104", "stock_name": "上汽集团", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "汽车", "first_seal_time": "14:20", "seal_amount": 3000, "seal_ratio": 0.7, "open_count": 2, "change_pct": 9.98, "market_cap": 400, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600795", "stock_name": "国电电力", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "电力", "first_seal_time": "14:30", "seal_amount": 1500, "seal_ratio": 0.58, "open_count": 1, "change_pct": 9.95, "market_cap": 160, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "601991", "stock_name": "大唐发电", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "电力", "first_seal_time": "14:40", "seal_amount": 1200, "seal_ratio": 0.55, "open_count": 1, "change_pct": 9.96, "market_cap": 120, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000625", "stock_name": "长安汽车", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "汽车", "first_seal_time": "14:45", "seal_amount": 2500, "seal_ratio": 0.68, "open_count": 1, "change_pct": 9.97, "market_cap": 300, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000800", "stock_name": "一汽解放", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "汽车", "first_seal_time": "14:50", "seal_amount": 1800, "seal_ratio": 0.62, "open_count": 2, "change_pct": 9.98, "market_cap": 180, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "600690", "stock_name": "海尔智家", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "家电", "first_seal_time": "14:55", "seal_amount": 2200, "seal_ratio": 0.65, "open_count": 1, "change_pct": 9.95, "market_cap": 250, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
        {"stock_code": "000333", "stock_name": "美的集团", "board_height": 1, "board_type": "换手板", "market_type": "主板", "sector_name": "家电", "first_seal_time": "14:58", "seal_amount": 3500, "seal_ratio": 0.75, "open_count": 1, "change_pct": 10.0, "market_cap": 500, "is_st": False, "date": datetime.now().strftime("%Y-%m-%d"), "created_at": datetime.now()},
    ]
    
    for board in boards:
        db_client.insert_one(collection, board)
    
    print(f"连板数据插入: {len(boards)}条 (4只连板 + {len(boards)-4}只首板)")
    return boards


def init_broken_data():
    """初始化炸板数据"""
    collection = MONGODB_CONFIG["collections"]["broken_boards"]
    
    broken = [
        {
            "stock_code": "000002",
            "stock_name": "万科A",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 2,
            "before_board_type": "换手板",
            "market_type": "主板",
            "sector_name": "房地产",
            "first_break_time": "10:30",
            "re_seal_status": "未回封",
            "daily_drop_pct": -7.2,
            "turnover_rate": 22.5,
            "open_count": 5,
            "market_cap": 200,
            "is_st": False,
            "is_leader": False,
            "created_at": datetime.now(),
        },
        {
            "stock_code": "000858",
            "stock_name": "五粮液",
            "date": datetime.now().strftime("%Y-%m-%d"),
            "board_height": 1,
            "before_board_type": "一字板",
            "market_type": "主板",
            "sector_name": "AI大模型",
            "first_break_time": "14:20",
            "re_seal_status": "部分回封",
            "daily_drop_pct": -4.5,
            "turnover_rate": 15.3,
            "open_count": 3,
            "market_cap": 600,
            "is_st": False,
            "is_leader": True,
            "created_at": datetime.now(),
        },
    ]
    
    for b in broken:
        db_client.insert_one(collection, b)
    
    print(f"炸板数据插入: {len(broken)}条")
    return broken


def main():
    print("="*50)
    print("初始化示例数据")
    print("="*50)
    
    # 清空旧数据（可选）
    print("\n正在插入新数据...")
    
    init_market_data()
    init_sector_data()
    init_board_data()
    init_broken_data()
    
    print("\n" + "="*50)
    print("数据初始化完成！")
    print("="*50)


if __name__ == "__main__":
    main()
