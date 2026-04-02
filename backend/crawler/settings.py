"""
Scrapy项目设置文件
"""

import sys
from pathlib import Path

# 添加项目根目录到路径（backend 目录）
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

from config.settings import Config

# ====================
# Scrapy基础设置
# ====================

# 项目名称
BOT_NAME = "news_crawler"

# 爬虫模块路径
SPIDER_MODULES = ["spiders"]
NEWSPIDER_MODULE = "spiders"

# ====================
# 爬虫行为设置
# ====================

# 遵守robots.txt规则
ROBOTSTXT_OBEY = True

# 并发请求数
CONCURRENT_REQUESTS = 4

# 请求延迟（秒）
DOWNLOAD_DELAY = Config.CRAWLER.REQUEST_DELAY

# 随机化延迟范围
RANDOMIZE_DOWNLOAD_DELAY = True

# 每个域名的并发数
CONCURRENT_REQUESTS_PER_DOMAIN = 2

# 请求超时
DOWNLOAD_TIMEOUT = Config.CRAWLER.REQUEST_TIMEOUT

# 重试设置
RETRY_ENABLED = True
RETRY_TIMES = Config.CRAWLER.MAX_RETRIES
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# ====================
# 中间件设置
# ====================

# 下载器中间件
DOWNLOADER_MIDDLEWARES = {
    "crawler.middlewares.UserAgentMiddleware": 400,
    "crawler.middlewares.CustomRetryMiddleware": 550,
    # 如需代理: "scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware": 750,
}

# 爬虫中间件
SPIDER_MIDDLEWARES = {
    "scrapy.spidermiddlewares.urllength.UrlLengthMiddleware": None,
}

# ====================
# 管道设置
# ====================

# 项目管道（处理顺序从小到大）
ITEM_PIPELINES = {
    "crawler.pipelines.DataCleaningPipeline": 100,
    "crawler.pipelines.DatabasePipeline": 200,
    "crawler.pipelines.AnalysisPipeline": 300,
}

# ====================
# 扩展设置
# ====================

# 启用的扩展
EXTENSIONS = {
    "scrapy.extensions.telnet.TelnetConsole": None,
    "crawler.extensions.SpiderOpenCloseLogging": 500,
}

# ====================
# 日志设置
# ====================

LOG_ENABLED = True
LOG_LEVEL = Config.CRAWLER.LOG_LEVEL
LOG_FORMAT = Config.CRAWLER.LOG_FORMAT
LOG_FILE = str(Config.CRAWLER.LOG_DIR / "scrapy.log")

# ====================
# 编码与存储
# ====================

# 默认编码
FEED_EXPORT_ENCODING = "utf-8"

# 请求默认头
DEFAULT_REQUEST_HEADERS = Config.CRAWLER.DEFAULT_HEADERS

# ====================
# 性能优化
# ====================

# 自动限速
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0

# HTTP缓存（开发时可启用）
# HTTPCACHE_ENABLED = True
# HTTPCACHE_EXPIRATION_SECS = 86400
# HTTPCACHE_DIR = "httpcache"

# ====================
# 数据去重
# ====================

# 启用请求去重
DUPEFILTER_CLASS = "scrapy.dupefilters.RFPDupeFilter"

# 请求指纹过期时间（秒）
# DUPEFILTER_DEBUG = False

# ====================
# 自定义设置
# ====================

# 新闻源配置
NEWS_SOURCES = Config.NEWS_SOURCES.SOURCES

# 数据库连接
DATABASE_URL = Config.DATABASE.get_database_url()

# 分析配置
ANALYSIS_CONFIG = {
    "sentiment_enabled": True,
    "keyword_enabled": True,
    "topic_enabled": False,  # 默认关闭，数据量大了再开
}
