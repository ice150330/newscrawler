# 新闻舆情采集与分析系统

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Node.js-18+-green.svg" alt="Node.js">
  <img src="https://img.shields.io/badge/MySQL-8.0+-orange.svg" alt="MySQL">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

基于 **Scrapy + FastAPI + Vue3** 的新闻采集与舆情分析系统，支持新闻数据采集、情感分析、关键词提取、舆情报告生成等功能。

## ✨ 功能特性

### 数据采集
- 🕷️ 基于 Scrapy 的新闻爬虫，支持中国新闻网等主流新闻源
- ⚡ 可调节采集参数（数量、延迟）
- 📊 实时查看爬虫运行状态和日志
- 📝 采集记录持久化存储

### 数据分析
- 😊 情感分析：自动识别文章情感倾向（正面/负面/中性）
- 🔑 关键词提取：基于 TF-IDF 算法提取文章关键词
- 📈 舆情报告：生成多维度舆情分析报告

### 数据可视化
- 📊 数据大屏：实时展示采集统计、情感分布、热门关键词
- 📈 趋势图表：支持时间趋势、分类统计等多种图表
- 🗺️ 词云展示：直观展示高频关键词

## 🛠️ 技术栈

### 后端
| 技术 | 版本 | 用途 |
|------|------|------|
| Python | 3.9+ | 编程语言 |
| FastAPI | 0.135+ | Web 框架 |
| Scrapy | 2.12+ | 爬虫框架 |
| SQLAlchemy | 2.0+ | ORM 框架 |
| MySQL | 8.0+ | 数据库 |
| SnowNLP | 0.12+ | 中文情感分析 |
| jieba | 0.42+ | 中文分词 |

### 前端
| 技术 | 版本 | 用途 |
|------|------|------|
| Vue 3 | 3.4+ | 前端框架 |
| TypeScript | 5.0+ | 类型支持 |
| Vite | 5.4+ | 构建工具 |
| Naive UI | 2.40+ | UI 组件库 |
| ECharts | 5.4+ | 图表库 |
| Pinia | 2.2+ | 状态管理 |

## 🚀 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- MySQL 8.0+

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd crawler
```

### 2. 配置 MySQL

创建数据库：

```sql
CREATE DATABASE news_crawler 
  DEFAULT CHARACTER SET utf8mb4 
  COLLATE utf8mb4_unicode_ci;
```

编辑 `backend/.env` 配置数据库连接：

```ini
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=123456
MYSQL_DB=news_crawler
```

### 3. 启动后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库
python init_mysql.py

# 启动服务
python run.py
```

后端服务将运行在 http://localhost:8000

API 文档地址：http://localhost:8000/docs

### 4. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将运行在 http://localhost:5173

### 5. 访问系统

打开浏览器访问 http://localhost:5173

## 📖 使用指南

### 爬虫管理
1. 进入「爬虫管理」页面
2. 配置采集参数：
   - 采集数量：1-100 篇
   - 请求延迟：0-10 秒
   - 新闻源：目前支持中国新闻网
3. 点击「开始采集」按钮
4. 左侧查看实时日志，右侧查看历史记录

### 舆情分析
1. 进入「舆情分析」页面
2. 选择时间范围和新闻源
3. 查看情感分析、关键词云、舆情报告

## 📁 项目结构

```
crawler/
├── backend/                 # 后端服务
│   ├── api/                 # API 路由
│   │   ├── routes/          # 业务路由
│   │   ├── schemas/         # 数据模型
│   │   └── main.py          # 应用入口
│   ├── crawler/             # Scrapy 爬虫核心
│   │   ├── spiders/         # 爬虫实现
│   │   ├── middlewares.py   # 中间件
│   │   └── pipelines.py     # 数据管道
│   ├── spiders/             # 爬虫配置
│   │   └── chinanews_spider.py
│   ├── database/            # 数据库
│   │   ├── models.py        # 数据模型
│   │   └── database.py      # 连接配置
│   ├── analysis/            # 分析模块
│   │   ├── sentiment.py     # 情感分析
│   │   ├── keywords.py      # 关键词提取
│   │   └── topics.py        # 主题分析
│   ├── config/              # 配置文件
│   │   └── settings.py
│   ├── init_mysql.py        # 数据库初始化
│   ├── clear_data.py        # 数据清理
│   ├── requirements.txt     # 依赖列表
│   └── run.py               # 启动脚本
│
├── frontend/                # 前端服务
│   ├── src/
│   │   ├── api/             # API 接口
│   │   ├── assets/          # 静态资源
│   │   ├── components/      # 公共组件
│   │   ├── composables/     # 组合式函数
│   │   ├── layouts/         # 布局组件
│   │   ├── router/          # 路由配置
│   │   ├── service/         # 请求封装
│   │   ├── stores/          # 状态管理
│   │   ├── styles/          # 样式文件
│   │   ├── typings/         # 类型定义
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面视图
│   │   ├── App.vue
│   │   └── main.ts
│   ├── package.json
│   └── vite.config.ts
│
├── data/                    # 数据目录
├── logs/                    # 日志目录
├── docs/                    # 文档目录
├── .gitignore
├── README.md                # 本文件
└── README.en.md             # 英文文档
```

## 🔧 配置说明

### 爬虫配置
编辑 `backend/config/settings.py`：

```python
class CrawlerConfig:
    REQUEST_TIMEOUT = 30       # 请求超时
    REQUEST_DELAY = 1          # 默认请求延迟
    MAX_RETRIES = 3            # 最大重试次数
    LOG_LEVEL = "INFO"         # 日志级别
```

### 分析配置
```python
class AnalysisConfig:
    SENTIMENT_POSITIVE_THRESHOLD = 0.6   # 正面情感阈值
    SENTIMENT_NEGATIVE_THRESHOLD = -0.6  # 负面情感阈值
    KEYWORD_TOP_N = 10                   # 关键词数量
```

## 🛡️ 数据管理

### 清空数据
如需清空数据库数据：

```bash
cd backend
python clear_data.py
```

### 备份数据
```bash
# MySQL 备份
mysqldump -u root -p news_crawler > backup.sql
```

### 恢复数据
```bash
# MySQL 恢复
mysql -u root -p news_crawler < backup.sql
```

## 🐛 常见问题

### 1. 爬虫启动后状态丢失
- 检查 MySQL 连接是否正常
- 查看后端日志排查错误
- 确保 `logs/` 目录有写入权限

### 2. 前端页面加载慢
- 检查网络连接
- 清除浏览器缓存
- 重启前端开发服务器

### 3. 情感分析结果不准确
- 情感分析基于 SnowNLP，适合短文本
- 新闻标题比正文分析更准确
- 可通过添加自定义词典优化

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 [MIT](LICENSE) 许可证

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能 Web 框架
- [Scrapy](https://scrapy.org/) - 强大的爬虫框架
- [Vue.js](https://vuejs.org/) - 渐进式前端框架
- [Naive UI](https://www.naiveui.com/) - 优雅的 Vue 组件库

---

<p align="center">
  如果觉得项目有帮助，欢迎 ⭐ Star 支持！
</p>
