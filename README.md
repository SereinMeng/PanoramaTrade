# 全景复盘系统 (Panorama Review)

一键打板全景复盘系统 V1.0 - 基于量化5.8 v1版需求设计

## 项目概述

基于 v1版需求文档 P0 级核心功能开发，包含两大模块的完整 Web 应用：

### P0 - 一键打板全景复盘模块（6个板块）

| # | 板块名称 | 数据来源 | 状态 |
|---|----------|----------|------|
| 1 | 市场情绪全景看板 | xuangubao.cn API | ✅ 已有数据抓取 |
| 2 | 连板梯队全景表 | MySQL instocks → MongoDB | ✅ 已有数据同步 |
| 3 | 炸板全分类复盘 | 基于连板数据自动计算分析 | 🆕 新建 |
| 4 | 题材板块轮动复盘 | kaipanhong.com API | ✅ 已有数据抓取 |
| 5 | 龙虎榜打板专项复盘 | Excel/CSV 文件解析 | ✅ 已有数据处理 |
| 6 | 自定义复盘模板 | 筛选配置 + 模板管理 | 🆕 新建 |

### P0 - 个人交易量化复盘模块
- 交割单一键导入（同花顺/东方财富/通达信）
- 打板交易核心指标量化
- 盈亏归因分析
- 交易日记与回溯

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 后端 | Python 3.12 + FastAPI | RESTful API |
| 数据库 | MongoDB | 统一所有数据存储 |
| 前端 | Vue 3 + Element Plus | SPA 单页应用 |
| 图表 | ECharts 5 | 数据可视化 |
| 数据采集 | requests + schedule | 定时采集调度 |

## 项目结构

```
panorama-review/
├── backend/                          # FastAPI 后端
│   ├── app.py                        # 主应用入口
│   ├── config.py                     # 统一配置（6大板块）
│   ├── mongodb_client.py             # MongoDB 统一客户端
│   ├── requirements.txt              # Python 依赖
│   ├── api/                          # API 路由（7个模块）
│   │   ├── market_api.py             # 板块1: 市场情绪
│   │   ├── board_api.py              # 板块2: 连板梯队
│   │   ├── broken_api.py             # 板块3: 炸板复盘 🆕
│   │   ├── sector_api.py             # 板块4: 题材轮动
│   │   ├── dragon_tiger_api.py       # 板块5: 龙虎榜
│   │   ├── template_api.py           # 板块6: 自定义模板 🆕
│   │   ├── trading_api.py            # 交易复盘
│   │   └── collector_api.py          # 数据采集管理
│   ├── models/                       # 数据模型
│   │   └── __init__.py               # 所有 MongoDB 文档结构
│   ├── services/                     # 业务逻辑层
│   │   ├── market_service.py
│   │   ├── board_service.py
│   │   ├── broken_service.py         # 🆕
│   │   ├── sector_service.py
│   │   ├── dragon_tiger_service.py
│   │   ├── template_service.py       # 🆕
│   │   └── trading_service.py
│   └── data_collectors/              # 数据采集器
│       ├── market_mood_collector.py  # xuangubao API → MongoDB
│       ├── stock_import_collector.py # MySQL → MongoDB 同步
│       ├── sector_rotation_collector.py # kaipanhong API → MongoDB
│       ├── dragon_tiger_collector.py # Excel → MongoDB
│       ├── broken_board_calculator.py # 🆕 炸板自动检测
│       └── scheduler.py             # 统一调度器
├── frontend/                         # Vue 3 前端
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── App.vue                   # 主布局（侧边栏导航）
│       ├── main.js
│       ├── router/index.js           # 路由配置
│       ├── api/index.js              # API 接口封装
│       └── views/                    # 页面组件
│           ├── Dashboard.vue         # 全景复盘首页
│           ├── MarketMood.vue         # 板块1: 市场情绪
│           ├── BoardHierarchy.vue    # 板块2: 连板梯队
│           ├── BrokenBoard.vue       # 板块3: 炸板复盘 🆕
│           ├── SectorRotation.vue    # 板块4: 题材轮动
│           ├── DragonTiger.vue       # 板块5: 龙虎榜
│           ├── CustomTemplate.vue    # 板块6: 自定义模板 🆕
│           └── TradingReview.vue     # 个人交易复盘
└── README.md
```

## MongoDB 数据库设计

数据库名: `panorama_review`

| 集合名 | 用途 | 数据来源 |
|--------|------|----------|
| market_indicators | 市场情绪指标 | xuangubao API |
| stock_boards | 连板个股信息 | MySQL instocks |
| broken_boards | 炸板复盘数据 | 自动计算 🆕 |
| sector_data | 题材轮动数据 | kaipanhong API |
| dragon_tiger_records | 龙虎榜记录 | Excel 导入 |
| custom_templates | 用户复盘模板 | 前端配置 🆕 |
| trading_records | 个人交易记录 | 交割单导入 |

## 快速启动

### 1. 环境要求

- Python 3.12+
- Node.js 18+
- MongoDB 4.0+ (运行中)
- MySQL 8.0+ (可选，用于 stock_data_import)

### 2. 启动后端

```bash
cd panorama-review/backend

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动 FastAPI 服务 (端口 8008)
python app.py
```

访问 http://localhost:8008/docs 查看 API 文档

### 3. 启动前端

```bash
cd panorama-review/frontend

# 安装依赖
npm install

# 启动开发服务器 (端口 5173)
npm run dev
```

访问 http://localhost:5173 使用系统

### 4. 手动触发数据采集

```bash
# 执行每日盘后全量数据采集
curl -X POST http://localhost:8008/api/collector/run/daily-all

# 单独采集市场情绪
curl -X POST http://localhost:8008/api/collector/run/market-mood

# 导入龙虎榜 Excel 文件
curl -X POST http://localhost:8008/api/collector/import/dragon-tiger \
  -F "file=@龙虎榜数据.xlsx" -F "trade_date=2026-06-08"
```

## 已有数据项目合并说明

本系统合并了以下4个独立数据项目，将其统一到 MongoDB：

| 原项目 | 桌面路径 | 合并方式 |
|--------|----------|----------|
| Market Mood Data | 桌面/Market Mood Data/ | 直接适配，API → MongoDB |
| Sector Rotation Data | 桌面/Sector Rotation Data/ | 直接适配，API → MongoDB |
| stock_data_import | 桌面/stock_data_import/ | MySQL → MongoDB 同步 |
| dragon_tiger_replay-Date | 桌面/dragon_tiger_replay-Date/ | SQLite → MongoDB，保留 Excel 解析 |

## 🆕 新建板块设计说明

### 板块3: 炸板全分类复盘

**设计参考**: 参考 Market Mood 的数据采集+计算模式、Sector Rotation 的分类统计逻辑、Dragon Tiger 的多维度分析方式。

**核心逻辑**:
- 从 stock_boards 表中识别炸板股（涨幅回落/开板/换手率异常）
- 计算：首炸时间、峰值封单、回封情况、日内跌幅
- 统计：板块炸板分布、共性特征分析、时间分布
- 筛选：按时间/换手率/市值/开板次数多维度

### 板块6: 自定义复盘模板

**设计参考**: 参考连板梯队的筛选条件设计、各个板块的数据查询接口。

**核心逻辑**:
- 用户可保存多个复盘模板（筛选条件 + 显示模块组合）
- 支持一键加载模板，前端同步渲染筛选结果
- 模板持久化到 MongoDB

## API 概览

```
GET  /api/dashboard              # 首页聚合数据
GET  /api/market/latest          # 市场情绪最新数据
GET  /api/board/hierarchy        # 连板梯队
GET  /api/broken/list            # 炸板股列表 🆕
GET  /api/sector/list            # 题材板块列表
GET  /api/dragon-tiger/records   # 龙虎榜记录
GET  /api/template/list          # 用户模板列表 🆕
POST /api/trading/import         # 交割单导入
POST /api/collector/run/daily-all # 手动触发全量采集
```
