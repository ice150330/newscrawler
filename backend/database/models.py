"""
数据库模型定义
使用SQLAlchemy 2.0+ ORM与Mapped类型注解
"""

from datetime import datetime
from typing import Optional, List, cast

from sqlalchemy import (
    create_engine,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    Index,
    JSON,
    Engine,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    Session,
    sessionmaker,
)

from config.settings import Config


# 创建基类（SQLAlchemy 2.0风格）
class Base(DeclarativeBase):
    pass


class NewsArticle(Base):
    """新闻文章表"""

    __tablename__ = "news_articles"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="自增ID"
    )

    # 基础信息
    url: Mapped[str] = mapped_column(
        String(512), unique=True, nullable=False, comment="文章URL"
    )
    url_hash: Mapped[Optional[str]] = mapped_column(
        String(32), index=True, comment="URL哈希(MD5)"
    )
    title: Mapped[str] = mapped_column(String(512), nullable=False, comment="标题")
    content: Mapped[Optional[str]] = mapped_column(Text, comment="正文内容")
    summary: Mapped[Optional[str]] = mapped_column(Text, comment="摘要")
    description: Mapped[Optional[str]] = mapped_column(String(500), comment="SEO描述")

    # 来源信息
    source: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="新闻源标识"
    )
    source_name: Mapped[Optional[str]] = mapped_column(
        String(100), comment="新闻源名称"
    )
    author: Mapped[Optional[str]] = mapped_column(String(100), comment="作者")
    editor: Mapped[Optional[str]] = mapped_column(String(100), comment="编辑")
    origin_source: Mapped[Optional[str]] = mapped_column(
        String(200), comment="原始来源"
    )

    # 时间信息
    publish_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime, comment="发布时间"
    )
    crawl_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, comment="爬取时间"
    )
    update_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime, onupdate=datetime.now, comment="更新时间"
    )

    # 分类信息
    category: Mapped[Optional[str]] = mapped_column(String(50), comment="一级分类")
    subcategory: Mapped[Optional[str]] = mapped_column(String(50), comment="二级分类")
    tags: Mapped[Optional[str]] = mapped_column(String(500), comment="标签，逗号分隔")
    keywords_meta: Mapped[Optional[str]] = mapped_column(
        String(500), comment="SEO关键词"
    )

    # 文章属性
    article_type: Mapped[str] = mapped_column(
        String(20), default="original", comment="文章类型: original/reprint"
    )
    word_count: Mapped[int] = mapped_column(Integer, default=0, comment="字数")
    read_time: Mapped[int] = mapped_column(
        Integer, default=0, comment="预计阅读时间(分钟)"
    )
    location: Mapped[Optional[str]] = mapped_column(
        String(100), comment="地理位置/地域"
    )

    # 互动数据
    view_count: Mapped[int] = mapped_column(Integer, default=0, comment="阅读量")
    comment_count: Mapped[int] = mapped_column(Integer, default=0, comment="评论数")
    like_count: Mapped[int] = mapped_column(Integer, default=0, comment="点赞数")
    share_count: Mapped[int] = mapped_column(Integer, default=0, comment="分享数")

    # 媒体信息
    thumbnail: Mapped[Optional[str]] = mapped_column(String(512), comment="缩略图URL")
    images: Mapped[Optional[dict]] = mapped_column(JSON, comment="图片列表")
    videos: Mapped[Optional[dict]] = mapped_column(JSON, comment="视频列表")

    # 内容哈希（用于去重）
    content_hash: Mapped[Optional[str]] = mapped_column(
        String(32), index=True, comment="内容哈希(MD5)"
    )

    # 原始数据
    raw_html: Mapped[Optional[str]] = mapped_column(Text, comment="原始HTML")

    # 状态
    is_analyzed: Mapped[bool] = mapped_column(
        Boolean, default=False, comment="是否已分析"
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否删除")
    is_duplicate: Mapped[bool] = mapped_column(
        Boolean, default=False, comment="是否重复"
    )

    # 关联关系
    sentiment: Mapped[Optional["SentimentAnalysis"]] = relationship(
        "SentimentAnalysis", back_populates="article", uselist=False
    )
    keywords: Mapped[List["Keyword"]] = relationship(
        "Keyword", back_populates="article"
    )
    topics: Mapped[List["TopicAssignment"]] = relationship(
        "TopicAssignment", back_populates="article"
    )

    # 索引
    __table_args__ = (
        Index("idx_source_crawl", "source", "crawl_time"),
        Index("idx_publish_time", "publish_time"),
        Index("idx_category", "category"),
        Index("idx_is_analyzed", "is_analyzed"),
        Index("idx_url_hash", "url_hash"),
        Index("idx_content_hash", "content_hash"),
    )

    def __repr__(self) -> str:
        return f"<NewsArticle(id={self.id}, title={self.title[:30]}...)>"


class SentimentAnalysis(Base):
    """情感分析结果表"""

    __tablename__ = "sentiment_analysis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("news_articles.id"), unique=True, nullable=False
    )

    # 标题情感
    title_sentiment_score: Mapped[Optional[float]] = mapped_column(
        Float, comment="标题情感得分 0-1"
    )
    title_sentiment_label: Mapped[Optional[str]] = mapped_column(
        String(20), comment="标题情感标签"
    )

    # 正文情感
    content_sentiment_score: Mapped[Optional[float]] = mapped_column(
        Float, comment="正文情感得分 0-1"
    )
    content_sentiment_label: Mapped[Optional[str]] = mapped_column(
        String(20), comment="正文情感标签"
    )

    # 综合情感
    overall_sentiment_score: Mapped[Optional[float]] = mapped_column(
        Float, comment="综合情感得分"
    )
    overall_sentiment_label: Mapped[Optional[str]] = mapped_column(
        String(20), comment="综合情感标签"
    )

    # 细粒度情感（可选）
    emotion_details: Mapped[Optional[dict]] = mapped_column(
        JSON, comment="细粒度情感详情"
    )

    # 分析时间
    analysis_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # 关联
    article: Mapped["NewsArticle"] = relationship(
        "NewsArticle", back_populates="sentiment"
    )

    def __repr__(self) -> str:
        return f"<SentimentAnalysis(article_id={self.article_id}, label={self.overall_sentiment_label})>"


class Keyword(Base):
    """关键词表"""

    __tablename__ = "keywords"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("news_articles.id"), nullable=False
    )

    keyword: Mapped[str] = mapped_column(String(100), nullable=False, comment="关键词")
    weight: Mapped[Optional[float]] = mapped_column(Float, comment="权重/TF-IDF值")
    pos_tag: Mapped[Optional[str]] = mapped_column(String(20), comment="词性标注")

    # 关联
    article: Mapped["NewsArticle"] = relationship(
        "NewsArticle", back_populates="keywords"
    )

    # 索引
    __table_args__ = (
        Index("idx_keyword", "keyword"),
        Index("idx_article_keyword", "article_id", "keyword"),
    )

    def __repr__(self) -> str:
        return f"<Keyword(keyword={self.keyword}, weight={self.weight:.4f})>"


class Topic(Base):
    """主题表（LDA主题）"""

    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(
        Integer, unique=True, nullable=False, comment="主题编号"
    )

    # 主题信息
    name: Mapped[Optional[str]] = mapped_column(String(100), comment="主题名称/标签")
    keywords: Mapped[Optional[str]] = mapped_column(
        Text, comment="主题关键词，逗号分隔"
    )
    description: Mapped[Optional[str]] = mapped_column(Text, comment="主题描述")

    # 统计
    article_count: Mapped[int] = mapped_column(Integer, default=0, comment="文章数量")

    # 创建时间
    created_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # 关联
    assignments: Mapped[List["TopicAssignment"]] = relationship(
        "TopicAssignment", back_populates="topic"
    )

    def __repr__(self) -> str:
        return f"<Topic(id={self.topic_id}, name={self.name})>"


class TopicAssignment(Base):
    """文章-主题关联表"""

    __tablename__ = "topic_assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    article_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("news_articles.id"), nullable=False
    )
    topic_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("topics.topic_id"), nullable=False
    )

    # 主题分布概率
    probability: Mapped[Optional[float]] = mapped_column(
        Float, comment="属于该主题的概率"
    )

    # 关联
    article: Mapped["NewsArticle"] = relationship(
        "NewsArticle", back_populates="topics"
    )
    topic: Mapped["Topic"] = relationship("Topic", back_populates="assignments")

    # 唯一约束
    __table_args__ = (
        Index("idx_article_topic", "article_id", "topic_id", unique=True),
    )


class CrawlLog(Base):
    """爬虫日志表"""

    __tablename__ = "crawl_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    source: Mapped[str] = mapped_column(String(50), nullable=False, comment="新闻源")
    start_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, comment="开始时间"
    )
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="结束时间")

    # 统计
    total_count: Mapped[int] = mapped_column(Integer, default=0, comment="总数")
    new_count: Mapped[int] = mapped_column(Integer, default=0, comment="新增数")
    error_count: Mapped[int] = mapped_column(Integer, default=0, comment="错误数")

    # 状态
    status: Mapped[str] = mapped_column(
        String(20), default="running", comment="状态: running/success/failed"
    )
    message: Mapped[Optional[str]] = mapped_column(Text, comment="日志信息")

    # 索引
    __table_args__ = (Index("idx_source_time", "source", "start_time"),)

    def __repr__(self) -> str:
        return f"<CrawlLog(source={self.source}, status={self.status})>"


class DailyStats(Base):
    """每日统计表"""

    __tablename__ = "daily_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[str] = mapped_column(
        String(10), unique=True, nullable=False, comment="日期 YYYY-MM-DD"
    )

    # 基础统计
    total_articles: Mapped[int] = mapped_column(Integer, default=0, comment="文章总数")

    # 情感统计
    positive_count: Mapped[int] = mapped_column(
        Integer, default=0, comment="正向文章数"
    )
    negative_count: Mapped[int] = mapped_column(
        Integer, default=0, comment="负向文章数"
    )
    neutral_count: Mapped[int] = mapped_column(Integer, default=0, comment="中性文章数")
    avg_sentiment: Mapped[Optional[float]] = mapped_column(
        Float, comment="平均情感得分"
    )

    # 主题分布（JSON格式）
    topic_distribution: Mapped[Optional[dict]] = mapped_column(JSON, comment="主题分布")

    # 热门关键词（JSON格式）
    top_keywords: Mapped[Optional[dict]] = mapped_column(JSON, comment="热门关键词")

    # 舆情指数
    anxiety_index: Mapped[Optional[float]] = mapped_column(
        Float, comment="焦虑指数 0-100"
    )
    optimism_index: Mapped[Optional[float]] = mapped_column(
        Float, comment="乐观指数 0-100"
    )
    attention_index: Mapped[Optional[float]] = mapped_column(
        Float, comment="关注指数 0-100"
    )

    # 更新时间
    updated_time: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now
    )

    def __repr__(self) -> str:
        return f"<DailyStats(date={self.date}, articles={self.total_articles})>"


# ============================================
# 数据库连接管理
# ============================================


class DatabaseManager:
    """数据库管理器"""

    _instance: Optional["DatabaseManager"] = None
    _engine: Optional[Engine] = None
    _session_factory: Optional[sessionmaker] = None

    def __new__(cls) -> "DatabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init_db(self) -> "DatabaseManager":
        """初始化数据库"""
        if self._engine is None:
            self._engine = create_engine(
                Config.DATABASE.get_database_url(),
                echo=False,  # 生产环境设为False
                pool_pre_ping=True,  # 连接池健康检查，自动丢弃无效连接
                pool_size=10,  # 基础连接数
                max_overflow=20,  # 最大溢出连接数
                pool_recycle=3600,  # 每小时回收连接，防止连接失效
                pool_timeout=10,  # 获取连接超时时间(秒)
            )
            self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)

        # 创建所有表
        if self._engine is not None:
            Base.metadata.create_all(cast(Engine, self._engine))
        return self

    def get_session(self) -> Session | None:
        """获取数据库会话"""
        if self._session_factory is None:
            self.init_db()
        if self._session_factory is None:
            return None
        return self._session_factory()

    @property
    def engine(self) -> Engine | None:
        """获取数据库引擎"""
        if self._engine is None:
            self.init_db()
        return cast(Engine | None, self._engine)


# 全局数据库管理器实例
db_manager = DatabaseManager()


# 便捷函数
def init_database() -> None:
    """初始化数据库（创建表）"""
    db_manager.init_db()
    print(f"[OK] Database initialized: {Config.DATABASE.get_database_url()}")


def get_db_session() -> Session:
    """获取数据库会话"""
    session = db_manager.get_session()
    if session is None:
        raise RuntimeError("Failed to create database session")
    return session


from contextlib import contextmanager

@contextmanager
def session_scope():
    """
    数据库会话上下文管理器
    
    使用方式:
    with session_scope() as session:
        result = session.query(...)
    # 自动提交或回滚，并关闭连接
    """
    session = get_db_session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


def get_db():
    """
    FastAPI 依赖注入用的数据库会话生成器
    
    使用方式:
    @router.get("/items")
    async def get_items(db: Session = Depends(get_db)):
        return db.query(Item).all()
    """
    db = get_db_session()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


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
    "get_db",
    "session_scope",
]
