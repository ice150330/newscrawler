"""
数据库模型定义
使用SQLAlchemy ORM
"""

from datetime import datetime
from typing import Optional, List

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    Index,
    JSON,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session

from config.settings import Config

# 创建基类
Base = declarative_base()


class NewsArticle(Base):
    """新闻文章表"""

    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="自增ID")

    # 基础信息
    url = Column(String(512), unique=True, nullable=False, comment="文章URL")
    url_hash = Column(String(32), index=True, comment="URL哈希(MD5)")
    title = Column(String(512), nullable=False, comment="标题")
    content = Column(Text, comment="正文内容")
    summary = Column(Text, comment="摘要")
    description = Column(String(500), comment="SEO描述")

    # 来源信息
    source = Column(String(50), nullable=False, comment="新闻源标识")
    source_name = Column(String(100), comment="新闻源名称")
    author = Column(String(100), comment="作者")
    editor = Column(String(100), comment="编辑")
    origin_source = Column(String(200), comment="原始来源")

    # 时间信息
    publish_time = Column(DateTime, comment="发布时间")
    crawl_time = Column(DateTime, default=datetime.now, comment="爬取时间")
    update_time = Column(DateTime, onupdate=datetime.now, comment="更新时间")

    # 分类信息
    category = Column(String(50), comment="一级分类")
    subcategory = Column(String(50), comment="二级分类")
    tags = Column(String(500), comment="标签，逗号分隔")
    keywords_meta = Column(String(500), comment="SEO关键词")

    # 文章属性
    article_type = Column(
        String(20), default="original", comment="文章类型: original/reprint"
    )
    word_count = Column(Integer, default=0, comment="字数")
    read_time = Column(Integer, default=0, comment="预计阅读时间(分钟)")
    location = Column(String(100), comment="地理位置/地域")

    # 互动数据
    view_count = Column(Integer, default=0, comment="阅读量")
    comment_count = Column(Integer, default=0, comment="评论数")
    like_count = Column(Integer, default=0, comment="点赞数")
    share_count = Column(Integer, default=0, comment="分享数")

    # 媒体信息
    thumbnail = Column(String(512), comment="缩略图URL")
    images = Column(JSON, comment="图片列表")
    videos = Column(JSON, comment="视频列表")

    # 内容哈希（用于去重）
    content_hash = Column(String(32), index=True, comment="内容哈希(MD5)")

    # 原始数据
    raw_html = Column(Text, comment="原始HTML")

    # 状态
    is_analyzed = Column(Boolean, default=False, comment="是否已分析")
    is_deleted = Column(Boolean, default=False, comment="是否删除")
    is_duplicate = Column(Boolean, default=False, comment="是否重复")

    # 关联关系
    sentiment = relationship(
        "SentimentAnalysis", back_populates="article", uselist=False
    )
    keywords = relationship("Keyword", back_populates="article")
    topics = relationship("TopicAssignment", back_populates="article")

    # 索引
    __table_args__ = (
        Index("idx_source_crawl", "source", "crawl_time"),
        Index("idx_publish_time", "publish_time"),
        Index("idx_category", "category"),
        Index("idx_is_analyzed", "is_analyzed"),
        Index("idx_url_hash", "url_hash"),
        Index("idx_content_hash", "content_hash"),
    )

    def __repr__(self):
        return f"<NewsArticle(id={self.id}, title={self.title[:30]}...)>"


class SentimentAnalysis(Base):
    """情感分析结果表"""

    __tablename__ = "sentiment_analysis"

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(
        Integer, ForeignKey("news_articles.id"), unique=True, nullable=False
    )

    # 标题情感
    title_sentiment_score = Column(Float, comment="标题情感得分 0-1")
    title_sentiment_label = Column(String(20), comment="标题情感标签")

    # 正文情感
    content_sentiment_score = Column(Float, comment="正文情感得分 0-1")
    content_sentiment_label = Column(String(20), comment="正文情感标签")

    # 综合情感
    overall_sentiment_score = Column(Float, comment="综合情感得分")
    overall_sentiment_label = Column(String(20), comment="综合情感标签")

    # 细粒度情感（可选）
    emotion_details = Column(JSON, comment="细粒度情感详情")

    # 分析时间
    analysis_time = Column(DateTime, default=datetime.now)

    # 关联
    article = relationship("NewsArticle", back_populates="sentiment")

    def __repr__(self):
        return f"<SentimentAnalysis(article_id={self.article_id}, label={self.overall_sentiment_label})>"


class Keyword(Base):
    """关键词表"""

    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=False)

    keyword = Column(String(100), nullable=False, comment="关键词")
    weight = Column(Float, comment="权重/TF-IDF值")
    pos_tag = Column(String(20), comment="词性标注")

    # 关联
    article = relationship("NewsArticle", back_populates="keywords")

    # 索引
    __table_args__ = (
        Index("idx_keyword", "keyword"),
        Index("idx_article_keyword", "article_id", "keyword"),
    )

    def __repr__(self):
        return f"<Keyword(keyword={self.keyword}, weight={self.weight:.4f})>"


class Topic(Base):
    """主题表（LDA主题）"""

    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_id = Column(Integer, unique=True, nullable=False, comment="主题编号")

    # 主题信息
    name = Column(String(100), comment="主题名称/标签")
    keywords = Column(Text, comment="主题关键词，逗号分隔")
    description = Column(Text, comment="主题描述")

    # 统计
    article_count = Column(Integer, default=0, comment="文章数量")

    # 创建时间
    created_time = Column(DateTime, default=datetime.now)

    # 关联
    assignments = relationship("TopicAssignment", back_populates="topic")

    def __repr__(self):
        return f"<Topic(id={self.topic_id}, name={self.name})>"


class TopicAssignment(Base):
    """文章-主题关联表"""

    __tablename__ = "topic_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    article_id = Column(Integer, ForeignKey("news_articles.id"), nullable=False)
    topic_id = Column(Integer, ForeignKey("topics.topic_id"), nullable=False)

    # 主题分布概率
    probability = Column(Float, comment="属于该主题的概率")

    # 关联
    article = relationship("NewsArticle", back_populates="topics")
    topic = relationship("Topic", back_populates="assignments")

    # 唯一约束
    __table_args__ = (
        Index("idx_article_topic", "article_id", "topic_id", unique=True),
    )


class CrawlLog(Base):
    """爬虫日志表"""

    __tablename__ = "crawl_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)

    source = Column(String(50), nullable=False, comment="新闻源")
    start_time = Column(DateTime, default=datetime.now, comment="开始时间")
    end_time = Column(DateTime, comment="结束时间")

    # 统计
    total_count = Column(Integer, default=0, comment="总数")
    new_count = Column(Integer, default=0, comment="新增数")
    error_count = Column(Integer, default=0, comment="错误数")

    # 状态
    status = Column(
        String(20), default="running", comment="状态: running/success/failed"
    )
    message = Column(Text, comment="日志信息")

    # 索引
    __table_args__ = (Index("idx_source_time", "source", "start_time"),)

    def __repr__(self):
        return f"<CrawlLog(source={self.source}, status={self.status})>"


class DailyStats(Base):
    """每日统计表"""

    __tablename__ = "daily_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String(10), unique=True, nullable=False, comment="日期 YYYY-MM-DD")

    # 基础统计
    total_articles = Column(Integer, default=0, comment="文章总数")

    # 情感统计
    positive_count = Column(Integer, default=0, comment="正向文章数")
    negative_count = Column(Integer, default=0, comment="负向文章数")
    neutral_count = Column(Integer, default=0, comment="中性文章数")
    avg_sentiment = Column(Float, comment="平均情感得分")

    # 主题分布（JSON格式）
    topic_distribution = Column(JSON, comment="主题分布")

    # 热门关键词（JSON格式）
    top_keywords = Column(JSON, comment="热门关键词")

    # 舆情指数
    anxiety_index = Column(Float, comment="焦虑指数 0-100")
    optimism_index = Column(Float, comment="乐观指数 0-100")
    attention_index = Column(Float, comment="关注指数 0-100")

    # 更新时间
    updated_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<DailyStats(date={self.date}, articles={self.total_articles})>"


# ============================================
# 数据库连接管理
# ============================================


class DatabaseManager:
    """数据库管理器"""

    _instance = None
    _engine = None
    _session_factory = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init_db(self):
        """初始化数据库"""
        if self._engine is None:
            self._engine = create_engine(
                Config.DATABASE.get_database_url(),
                echo=False,  # 生产环境设为False
                pool_pre_ping=True,  # 连接池健康检查
            )
            self._session_factory = sessionmaker(bind=self._engine)

        # 创建所有表
        Base.metadata.create_all(self._engine)
        return self

    def get_session(self) -> Session:
        """获取数据库会话"""
        if self._session_factory is None:
            self.init_db()
        return self._session_factory()

    @property
    def engine(self):
        """获取数据库引擎"""
        if self._engine is None:
            self.init_db()
        return self._engine


# 全局数据库管理器实例
db_manager = DatabaseManager()


# 便捷函数
def init_database():
    """初始化数据库（创建表）"""
    db_manager.init_db()
    print(f"[OK] Database initialized: {Config.DATABASE.get_database_url()}")


def get_db_session() -> Session:
    """获取数据库会话"""
    session = db_manager.get_session()
    if session is None:
        raise RuntimeError("Failed to create database session")
    return session


# 模型导出
__all__ = [
    "Base",
    "NewsArticle",
    "SentimentAnalysis",
    "Keyword",
    "Topic",
    "TopicAssignment",
    "CrawlLog",
    "DailyStats",
    "DatabaseManager",
    "db_manager",
    "init_database",
    "get_db_session",
]
