# 多源新闻舆情分析系统

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Scrapy](https://img.shields.io/badge/Scrapy-2.11+-green.svg)](https://scrapy.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 基于 Scrapy 的新闻采集与舆情分析系统，支持多源新闻爬取、情感分析、主题建模和可视化展示。

## ✨ 功能特性

- 🕷️ **多源新闻采集** - 支持新浪、中新网、观察者网等多个新闻源
- 😊 **情感分析** - 基于 SnowNLP 的中文情感分析
- 🔑 **关键词提取** - TF-IDF 算法提取关键词
- 📊 **主题建模** - LDA 算法发现新闻主题
- 📈 **趋势预测** - Prophet 时间序列预测
- 🌐 **Web 管理** - FastAPI + Vue3 可视化界面，实时监控
- 📱 **数据大屏** - ECharts 图表展示舆情趋势

## 📁 项目结构

```
crawler/
├── backend/              # 后端服务（Python）
│   ├── api/              # FastAPI 路由
│   ├── config/           # 配置模块
│   ├── crawler/          # Scrapy 核心
│   ├── spiders/          # 爬虫模块
│   ├── database/         # 数据库模型
│   ├── analysis/         # 分析模块
│   ├── run.py            # 启动脚本
│   └── requirements.txt  # 后端依赖
├── frontend/             # 前端服务（Vue3）
│   ├── src/              # 源代码
│   ├── package.json      # 前端依赖
│   └── vite.config.ts    # Vite 配置
├── data/                 # 数据目录
├── docs/                 # 项目文档
└── logs/                 # 日志目录
```

## 🚀 快速开始

### 环境要求

- Python 3.9+
- Node.js 18+
- SQLite / MySQL

### 安装依赖

```bash
# 克隆项目
git clone https://gitee.com/w150330/crawler.git
cd crawler

# 后端依赖
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install
```

### 初始化

```bash
cd backend
python run.py init
```

### 启动服务

```bash
# 方式一：使用启动脚本（推荐）
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh

# 方式二：命令行启动

# 快速启动（推荐，无需 Redis）
cd backend
python run.py init     # 首次运行初始化数据库
python run.py start    # 快速启动 Web 服务

# 完整启动（需要 Redis）
python run.py web      # 启动 Web 服务
python run.py worker   # 启动 Celery Worker（需要 Redis）

# 开发模式（热重载）
python run.py web --reload

# 启动前端开发服务器（在 frontend 目录）
npm run dev
```

**启动模式说明：**

| 模式 | 命令 | 说明 | 依赖 |
|------|------|------|------|
| 快速启动 | `python run.py start` | 仅启动 Web 服务，爬虫/分析在线程中同步执行 | 无 |
| 标准 Web | `python run.py web` | 启动 Web 服务 | 无 |
| Celery Worker | `python run.py worker` | 异步任务处理服务 | Redis |

后端运行在 http://localhost:8000  
前端运行在 http://localhost:5173  
API 文档: http://localhost:8000/docs

### 启动爬虫

**方式一：前端界面启动（推荐）**

启动后端和前端后，在前端界面 "爬虫管理" 页面点击启动按钮即可。

**方式二：命令行启动**

```bash
cd backend

# 查看可用爬虫
python run.py list

# 启动新浪爬虫
python run.py spider sina

# 启动所有爬虫
python run.py spider
```

### 运行分析

**方式一：前端界面启动（推荐）**

启动后端和前端后，在前端界面 "舆情分析" 页面点击 "开始分析" 按钮即可。

**方式二：命令行运行**

```bash
cd backend
python run.py analysis
```

## 📊 数据模型

### 核心实体

- **NewsArticle** - 新闻文章
- **SentimentAnalysis** - 情感分析结果
- **Keyword** - 关键词
- **Topic** - 主题（LDA）
- **DailyStats** - 每日统计

## 📚 命令行工具

后端提供了完整的命令行工具，支持以下命令：

```bash
cd backend

# 初始化数据库
python run.py init

# Web 服务
python run.py web              # 启动 FastAPI 服务
python run.py web --reload    # 开发模式（热重载）
python run.py web --port 3000 # 指定端口

# Celery Worker（异步任务）
python run.py worker          # 启动 Celery Worker

# 开发模式（Web + Worker）
python run.py dev             # 同时启动 Web 和 Worker

# 爬虫管理
python run.py list            # 列出所有爬虫
python run.py spider sina     # 启动新浪爬虫
python run.py spider          # 启动所有爬虫

# 分析任务
python run.py analysis        # 运行分析任务
```

## ⚙️ 系统架构

### 后端服务

| 服务 | 说明 | 默认端口 |
|------|------|----------|
| FastAPI | Web API 服务 | 8000 |
| Celery Worker | 异步任务处理器 | - |
| Redis | Celery 消息队列 | 6379 |

### API 接口

| 路径 | 说明 |
|------|------|
| GET /api/spiders | 获取爬虫列表 |
| POST /api/spiders/run | 启动爬虫 |
| GET /api/spiders/tasks/{task_id} | 获取任务状态 |
| POST /api/analysis/run | 启动分析任务 |
| GET /api/analysis/status/{task_id} | 获取分析状态 |
| GET /api/system/status | 获取系统状态 |
| GET /api/articles | 获取文章列表 |
| GET /api/stats | 获取统计数据 |

## 🛠️ 配置说明

编辑 `backend/config/settings.py`：

```python
# 数据库配置
DatabaseConfig.DB_TYPE = "sqlite"  # sqlite 或 mysql

# 启用爬虫
NewsSourceConfig.SOURCES["sina"]["enabled"] = True

# 爬虫延迟（秒）
CrawlerConfig.REQUEST_DELAY = 1
```

## 📚 项目文档

- [可行性分析报告](docs/可行性分析报告.md)
- [项目开题报告](docs/项目开题报告.md)
- [开发文档](docs/开发文档.md)

## 🤝 贡献指南

1. Fork 本仓库
2. 创建 Feature 分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可协议

本项目基于 MIT 协议开源，详见 [LICENSE](LICENSE) 文件。

## ⚠️ 免责声明

本项目仅供学习和研究使用，请遵守相关网站的 robots.txt 协议和使用条款。

---

**项目地址**: https://gitee.com/w150330/crawler