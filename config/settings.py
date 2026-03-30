"""
项目配置文件
使用Python模块方式，支持动态配置和类型提示
"""

import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# ============================================
# 爬虫配置
# ============================================
class CrawlerConfig:
    """爬虫相关配置"""
    
    # 请求配置
    REQUEST_TIMEOUT = 30  # 请求超时时间（秒）
    REQUEST_DELAY = 1  # 请求间隔（秒）
    MAX_RETRIES = 3  # 最大重试次数
    
    # User-Agent列表
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    ]
    
    # 请求头
    DEFAULT_HEADERS = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
    }


# ============================================
# 数据库配置
# ============================================
class DatabaseConfig:
    """数据库配置"""
    
    # 数据库类型: sqlite / mysql
    DB_TYPE = "sqlite"
    
    # SQLite配置
    SQLITE_DB_PATH = BASE_DIR / "data" / "news_crawler.db"
    
    # MySQL配置（当DB_TYPE=mysql时使用）
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DB = os.getenv("MYSQL_DB", "news_crawler")
    
    @classmethod
    def get_database_url(cls) -> str:
        """获取数据库连接URL"""
        if cls.DB_TYPE == "sqlite":
            return f"sqlite:///{cls.SQLITE_DB_PATH}"
        else:
            return (
                f"mysql+pymysql://{cls.MYSQL_USER}:{cls.MYSQL_PASSWORD}"
                f"@{cls.MYSQL_HOST}:{cls.MYSQL_PORT}/{cls.MYSQL_DB}"
                f"?charset=utf8mb4"
            )


# ============================================
# 新闻源配置
# ============================================
class NewsSourceConfig:
    """新闻源配置"""
    
    # 新闻源列表
    SOURCES = {
        "sina": {
            "name": "新浪新闻",
            "enabled": True,
            "base_url": "https://news.sina.com.cn",
            "list_urls": [
                "https://news.sina.com.cn/china/",
                "https://news.sina.com.cn/world/",
            ],
            "update_interval": 300,  # 更新间隔（秒）
        },
        "chinanews": {
            "name": "中国新闻网",
            "enabled": True,
            "base_url": "https://www.chinanews.com",
            "list_urls": [
                "https://www.chinanews.com/scroll-news/news1.html",
            ],
            "update_interval": 300,
        },
        "guancha": {
            "name": "观察者网",
            "enabled": True,
            "base_url": "https://www.guancha.cn",
            "list_urls": [
                "https://www.guancha.cn/mainnews-yw/list_1.shtml",
            ],
            "update_interval": 600,
        },
        "thepaper": {
            "name": "澎湃新闻",
            "enabled": False,  # 默认禁用，需要处理动态加载
            "base_url": "https://www.thepaper.cn",
            "list_urls": [
                "https://www.thepaper.cn/",
            ],
            "update_interval": 300,
        },
    }


# ============================================
# 分析模块配置
# ============================================
class AnalysisConfig:
    """分析模块配置"""
    
    # 情感分析
    SENTIMENT_POSITIVE_THRESHOLD = 0.6  # 正向阈值
    SENTIMENT_NEGATIVE_THRESHOLD = 0.4  # 负向阈值
    
    # 主题建模
    LDA_NUM_TOPICS = 10  # 主题数量
    LDA_PASSES = 15  # 训练轮数
    
    # 关键词提取
    KEYWORD_TOPK = 10  # 提取关键词数量
    
    # 停用词文件路径
    STOPWORDS_PATH = BASE_DIR / "config" / "stopwords.txt"


# ============================================
# 日志配置
# ============================================
class LogConfig:
    """日志配置"""
    
    LOG_DIR = BASE_DIR / "logs"
    LOG_LEVEL = "INFO"  # DEBUG / INFO / WARNING / ERROR
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE_MAX_BYTES = 10 * 1024 * 1024  # 10MB
    LOG_FILE_BACKUP_COUNT = 5


# ============================================
# 导出所有配置
# ============================================
class Config:
    """统一配置类"""
    BASE_DIR = BASE_DIR
    CRAWLER = CrawlerConfig
    DATABASE = DatabaseConfig
    NEWS_SOURCES = NewsSourceConfig
    ANALYSIS = AnalysisConfig
    LOG = LogConfig


# 便捷导入
__all__ = ["Config"]
