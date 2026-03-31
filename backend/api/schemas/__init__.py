"""
Pydantic 数据模型
用于请求验证和响应序列化
"""

from .article import Article, ArticleList, ArticleDetail, ArticleQuery
from .spider import Spider, SpiderRunRequest, SpiderRunResponse, SpiderConfigUpdate
from .stats import StatsData, TrendData, SourceStats, SentimentStats
from .sentiment import SentimentData, SentimentDetail
from .keyword import Keyword, KeywordWeight
from .common import ResponseModel, PaginationParams, ListResponse

__all__ = [
    "Article",
    "ArticleList",
    "ArticleDetail",
    "ArticleQuery",
    "Spider",
    "SpiderRunRequest",
    "SpiderRunResponse",
    "SpiderConfigUpdate",
    "StatsData",
    "TrendData",
    "SourceStats",
    "SentimentStats",
    "SentimentData",
    "SentimentDetail",
    "Keyword",
    "KeywordWeight",
    "ResponseModel",
    "PaginationParams",
    "ListResponse",
]
