"""
统计数据模型
"""

from typing import Dict, List, Optional
from pydantic import BaseModel


class SentimentStats(BaseModel):
    """情感统计"""
    positive: int = 0
    neutral: int = 0
    negative: int = 0


class SourceStats(BaseModel):
    """来源统计"""
    name: str
    count: int


class StatsData(BaseModel):
    """统计数据"""
    total_articles: int
    today_articles: int
    sources: Dict[str, int]
    sentiment: SentimentStats


class TrendData(BaseModel):
    """趋势数据"""
    date: str
    count: int
    positive: int = 0
    neutral: int = 0
    negative: int = 0
    avg_sentiment: Optional[float] = None
