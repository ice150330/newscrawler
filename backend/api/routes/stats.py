"""
统计相关 API
"""

from datetime import datetime, timedelta
from typing import Dict
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import get_db_session, NewsArticle, SentimentAnalysis
from api.schemas import ResponseModel, StatsData, SentimentStats

router = APIRouter()


@router.get("/stats", response_model=ResponseModel[StatsData])
async def get_stats(db: Session = Depends(get_db_session)):
    """获取统计数据"""

    # 总文章数
    total_articles = (
        db.query(NewsArticle).filter(NewsArticle.is_deleted == False).count()
    )

    # 今日文章数
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_articles = (
        db.query(NewsArticle).filter(NewsArticle.crawl_time >= today).count()
    )

    # 情感统计
    sentiment_stats = (
        db.query(
            SentimentAnalysis.overall_sentiment_label, func.count(SentimentAnalysis.id)
        )
        .group_by(SentimentAnalysis.overall_sentiment_label)
        .all()
    )

    sentiment_data = SentimentStats()
    for label, count in sentiment_stats:
        if label == "positive":
            sentiment_data.positive = count
        elif label == "negative":
            sentiment_data.negative = count
        elif label == "neutral":
            sentiment_data.neutral = count

    # 来源统计
    source_stats = (
        db.query(NewsArticle.source, func.count(NewsArticle.id))
        .group_by(NewsArticle.source)
        .all()
    )

    source_data = {source: count for source, count in source_stats}

    data = StatsData(
        total_articles=total_articles,
        today_articles=today_articles,
        sources=source_data,
        sentiment=sentiment_data,
    )

    return ResponseModel(data=data)


@router.get("/stats/sources", response_model=ResponseModel[Dict[str, int]])
async def get_source_stats(db: Session = Depends(get_db_session)):
    """获取来源分布统计"""
    source_stats = (
        db.query(NewsArticle.source, func.count(NewsArticle.id))
        .group_by(NewsArticle.source)
        .all()
    )

    data = {source: count for source, count in source_stats}
    return ResponseModel(data=data)
