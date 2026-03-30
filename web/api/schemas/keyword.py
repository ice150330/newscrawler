"""
关键词数据模型
"""

from typing import Optional
from pydantic import BaseModel


class Keyword(BaseModel):
    """关键词统计"""
    word: str
    count: int
    weight: float


class KeywordWeight(BaseModel):
    """关键词权重"""
    word: str
    weight: float
