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
# 启动后端（在 backend 目录）
python run.py web

# 启动前端开发服务器（在 frontend 目录）
npm run dev
```

后端运行在 http://localhost:8000  
前端运行在 http://localhost:3000

### 启动爬虫

```bash
cd backend

# 查看可用爬虫
python run.py list

# 启动新浪爬虫
python run.py spider sina

# 启动所有爬虫
python run.py spider
```

## 📊 数据模型

### 核心实体

- **NewsArticle** - 新闻文章
- **SentimentAnalysis** - 情感分析结果
- **Keyword** - 关键词
- **Topic** - 主题（LDA）
- **DailyStats** - 每日统计

## 🔧 配置说明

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