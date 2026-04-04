"""
项目配置文件
"""

import os
from pathlib import Path

# 加载 .env 文件
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

# 项目根目录
BASE_DIR = Path(__file__).parent.parent.parent


class DatabaseConfig:
    """MySQL数据库配置"""
    HOST = os.getenv("MYSQL_HOST", "localhost")
    PORT = int(os.getenv("MYSQL_PORT", 3306))
    USER = os.getenv("MYSQL_USER", "root")
    PASSWORD = os.getenv("MYSQL_PASSWORD", "123456")
    DB = os.getenv("MYSQL_DB", "news_crawler")

    @classmethod
    def get_database_url(cls) -> str:
        return f"mysql+pymysql://{cls.USER}:{cls.PASSWORD}@{cls.HOST}:{cls.PORT}/{cls.DB}?charset=utf8mb4"


class CrawlerConfig:
    """爬虫配置"""
    REQUEST_TIMEOUT = 30
    REQUEST_DELAY = 1
    MAX_RETRIES = 3
    LOG_LEVEL = "INFO"
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_DIR = BASE_DIR / "logs"
    
    DEFAULT_HEADERS = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    }
    
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    ]


class AnalysisConfig:
    """分析配置"""
    SENTIMENT_POSITIVE_THRESHOLD = 0.6
    SENTIMENT_NEGATIVE_THRESHOLD = -0.6
    KEYWORD_TOP_N = 10
    KEYWORD_TOPK = 10  # 别名，兼容旧代码
    KEYWORD_MIN_LENGTH = 2
    STOPWORDS_PATH = None  # 停用词路径，None 使用默认
    LDA_NUM_TOPICS = 5
    LDA_PASSES = 10


class NewsSourceConfig:
    """新闻源配置"""
    SOURCES = {
        "chinanews": {
            "name": "中国新闻网",
            "enabled": True,
            "base_url": "https://www.chinanews.com",
            "list_urls": [
                "https://www.chinanews.com/scroll-news/news1.html",
            ],
            "update_interval": 300,
            "max_articles_per_run": 100,
        },
    }


class Config:
    """统一配置"""
    BASE_DIR = BASE_DIR
    DATABASE = DatabaseConfig
    CRAWLER = CrawlerConfig
    NEWS_SOURCES = NewsSourceConfig
    ANALYSIS = AnalysisConfig
