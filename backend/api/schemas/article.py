"""
文章相关数据模型
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

from .sentiment import SentimentDetail
from .keyword import KeywordWeight


class ArticleBase(BaseModel):
    """文章基础模型"""

    title: str
    content: Optional[str] = None
    url: str
    source: str
    source_name: Optional[str] = None
    author: Optional[str] = None
    publish_time: Optional[datetime] = None
    category: Optional[str] = None
    tags: Optional[str] = None


class Article(ArticleBase):
    """文章列表项"""

    id: int
    crawl_time: Optional[datetime] = None
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None

    class Config:
        from_attributes = True


class ArticleDetail(Article):
    """文章详情"""

    summary: Optional[str] = None
    sentiment: Optional[SentimentDetail] = None
    keywords: List[KeywordWeight] = []


class ArticleList(BaseModel):
    """文章列表响应"""

    items: List[Article]
    total: int
    page: int
    size: int
    pages: int


class ArticleQuery(BaseModel):
    """文章查询参数"""

    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    keyword: Optional[str] = None
    source: Optional[str] = None
    sentiment: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
