"""
统计相关 API
"""

from datetime import datetime, timedelta
from typing import Dict, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import get_db_session, NewsArticle, SentimentAnalysis
from api.schemas import ResponseModel, StatsData, SentimentStats, SentimentData, TrendData, Keyword as KeywordSchema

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


@router.get("/stats/sentiment", response_model=ResponseModel[SentimentData])
async def get_sentiment_stats(db: Session = Depends(get_db_session)):
    """获取情感分布统计（代理端点）"""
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


@router.get("/stats/trend", response_model=ResponseModel[List[TrendData]])
async def get_sentiment_trend_stats(
    days: int = Query(7, ge=1, le=30), db: Session = Depends(get_db_session)
):
    """获取情感趋势统计（代理端点）"""
    from database.models import DailyStats

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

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


@router.get("/stats/keywords", response_model=ResponseModel[List[KeywordSchema]])
async def get_hot_keywords_stats(
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session),
):
    """获取热门关键词统计（代理端点）"""
    from database.models import Keyword

    since = datetime.now() - timedelta(days=days)

    hot_keywords = (
        db.query(
            Keyword.keyword,
            func.count(Keyword.id).label("count"),
            func.avg(Keyword.weight).label("avg_weight"),
        )
        .join(NewsArticle)
        .filter(NewsArticle.crawl_time >= since)
        .group_by(Keyword.keyword)
        .order_by(func.count(Keyword.id).desc())
        .limit(limit)
        .all()
    )

    data = [
        KeywordSchema(word=word, count=count, weight=round(avg_weight, 4))
        for word, count, avg_weight in hot_keywords
    ]

    return ResponseModel(data=data)
