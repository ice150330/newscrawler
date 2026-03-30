"""
情感分析数据模型
"""

from typing import Optional
from pydantic import BaseModel


class SentimentData(BaseModel):
    """情感分布数据"""
    positive: int
    neutral: int
    negative: int


class SentimentDetail(BaseModel):
    """详细情感分析"""
    title_score: Optional[float] = None
    title_label: Optional[str] = None
    content_score: Optional[float] = None
    content_label: Optional[str] = None
    overall_score: Optional[float] = None
    overall_label: Optional[str] = None
