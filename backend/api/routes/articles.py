"""
文章相关 API
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database.models import get_db_session, NewsArticle, SentimentAnalysis
from api.schemas import (
    ResponseModel,
    Article,
    ArticleList,
    ArticleDetail,
    ArticleQuery,
    SentimentDetail,
    KeywordWeight,
)

router = APIRouter()


@router.get("/articles", response_model=ResponseModel[ArticleList])
async def get_articles(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    source: Optional[str] = None,
    sentiment: Optional[str] = None,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db_session),
):
    """获取文章列表"""

    # 构建查询
    query = db.query(NewsArticle).filter(NewsArticle.is_deleted == False)

    if source:
        query = query.filter(NewsArticle.source == source)

    if sentiment:
        query = query.join(SentimentAnalysis).filter(
            SentimentAnalysis.overall_sentiment_label == sentiment
        )

    if keyword:
        query = query.filter(NewsArticle.title.contains(keyword))

    # 统计总数
    total = query.count()

    # 分页查询
    articles = (
        query.order_by(NewsArticle.crawl_time.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    # 格式化数据
    items = []
    for article in articles:
        item = Article(
            id=article.id,
            title=article.title,
            url=article.url,
            source=article.source,
            source_name=article.source_name,
            author=article.author,
            publish_time=article.publish_time,
            crawl_time=article.crawl_time,
            category=article.category,
            tags=article.tags,
            sentiment_label=article.sentiment.overall_sentiment_label
            if article.sentiment
            else None,
            sentiment_score=article.sentiment.overall_sentiment_score
            if article.sentiment
            else None,
        )
        items.append(item)

    pages = (total + size - 1) // size

    return ResponseModel(
        data=ArticleList(items=items, total=total, page=page, size=size, pages=pages)
    )


@router.get("/articles/{article_id}", response_model=ResponseModel[ArticleDetail])
async def get_article(article_id: int, db: Session = Depends(get_db_session)):
    """获取文章详情"""

    article = db.query(NewsArticle).get(article_id)

    if not article:
        return ResponseModel(success=False, message="文章不存在")

    # 构建情感数据
    sentiment = None
    if article.sentiment:
        sentiment = SentimentDetail(
            title_score=article.sentiment.title_sentiment_score,
            title_label=article.sentiment.title_sentiment_label,
            content_score=article.sentiment.content_sentiment_score,
            content_label=article.sentiment.content_sentiment_label,
            overall_score=article.sentiment.overall_sentiment_score,
            overall_label=article.sentiment.overall_sentiment_label,
        )

    # 构建关键词数据
    keywords = [
        KeywordWeight(word=k.keyword, weight=k.weight) for k in article.keywords
    ]

    data = ArticleDetail(
        id=article.id,
        title=article.title,
        content=article.content,
        url=article.url,
        source=article.source,
        source_name=article.source_name,
        author=article.author,
        publish_time=article.publish_time,
        crawl_time=article.crawl_time,
        category=article.category,
        tags=article.tags,
        summary=article.summary,
        sentiment=sentiment,
        keywords=keywords,
    )

    return ResponseModel(data=data)


@router.delete("/articles/{article_id}", response_model=ResponseModel)
async def delete_article(article_id: int, db: Session = Depends(get_db_session)):
    """删除文章（软删除）"""

    article = db.query(NewsArticle).get(article_id)

    if not article:
        return ResponseModel(success=False, message="文章不存在")

    from sqlalchemy import update

    db.execute(
        update(NewsArticle).where(NewsArticle.id == article_id).values(is_deleted=True)
    )
    db.commit()

    return ResponseModel(message="文章已删除")
