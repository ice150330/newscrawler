"""
关键词相关 API
"""

from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import get_db_session, Keyword, NewsArticle
from web.api.schemas import ResponseModel, Keyword as KeywordSchema

router = APIRouter()


@router.get("/keywords/hot", response_model=ResponseModel[List[KeywordSchema]])
async def get_hot_keywords(
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    """获取热门关键词"""
    
    since = datetime.now() - timedelta(days=days)
    
    # 查询热门关键词
    hot_keywords = db.query(
        Keyword.keyword,
        func.count(Keyword.id).label("count"),
        func.avg(Keyword.weight).label("avg_weight"),
    ).join(NewsArticle).filter(
        NewsArticle.crawl_time >= since
    ).group_by(Keyword.keyword).order_by(
        func.count(Keyword.id).desc()
    ).limit(limit).all()
    
    data = [
        KeywordSchema(
            word=word,
            count=count,
            weight=round(avg_weight, 4)
        )
        for word, count, avg_weight in hot_keywords
    ]
    
    return ResponseModel(data=data)


@router.get("/keywords/search")
async def search_keywords(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db_session)
):
    """搜索关键词"""
    
    keywords = db.query(Keyword).filter(
        Keyword.keyword.contains(q)
    ).group_by(Keyword.keyword).limit(limit).all()
    
    data = [
        {"word": k.keyword, "weight": k.weight}
        for k in keywords
    ]
    
    return ResponseModel(data=data)
