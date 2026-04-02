"""
情感分析相关 API
"""

from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.models import get_db_session, DailyStats
from api.schemas import ResponseModel, SentimentData, TrendData

router = APIRouter()


@router.get("/sentiment", response_model=ResponseModel[SentimentData])
async def get_sentiment_distribution(db: Session = Depends(get_db_session)):
    """获取情感分布统计"""
    from sqlalchemy import func
    from database.models import SentimentAnalysis

    sentiment_stats = (
        db.query(
            SentimentAnalysis.overall_sentiment_label, func.count(SentimentAnalysis.id)
        )
        .group_by(SentimentAnalysis.overall_sentiment_label)
        .all()
    )

    data = SentimentData(positive=0, neutral=0, negative=0)
    for label, count in sentiment_stats:
        if label == "positive":
            data.positive = count
        elif label == "negative":
            data.negative = count
        elif label == "neutral":
            data.neutral = count

    return ResponseModel(data=data)


@router.get("/sentiment/trend", response_model=ResponseModel[List[TrendData]])
async def get_sentiment_trend(
    days: int = Query(7, ge=1, le=30), db: Session = Depends(get_db_session)
):
    """获取情感趋势"""

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # 查询每日情感统计
    daily_stats = (
        db.query(DailyStats)
        .filter(DailyStats.date >= start_date.strftime("%Y-%m-%d"))
        .order_by(DailyStats.date)
        .all()
    )

    data = [
        TrendData(
            date=stat.date,
            count=stat.total_articles,
            positive=stat.positive_count,
            negative=stat.negative_count,
            neutral=stat.neutral_count,
            avg_sentiment=stat.avg_sentiment,
        )
        for stat in daily_stats
    ]

    return ResponseModel(data=data)
