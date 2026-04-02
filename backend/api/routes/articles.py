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
            id=int(article.id) if article.id else 0,
            title=str(article.title) if article.title else "",
            url=str(article.url) if article.url else "",
            source=str(article.source) if article.source else "",
            source_name=str(article.source_name) if article.source_name else "",
            author=str(article.author) if article.author else None,
            publish_time=article.publish_time,
            crawl_time=article.crawl_time if article.crawl_time else datetime.now(),
            category=str(article.category) if article.category else None,
            tags=str(article.tags) if article.tags else None,
            sentiment_label=str(article.sentiment.overall_sentiment_label)
            if article.sentiment
            else None,
            sentiment_score=float(article.sentiment.overall_sentiment_score)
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
        id=int(article.id) if article.id else 0,
        title=str(article.title) if article.title else "",
        content=str(article.content) if article.content else "",
        url=str(article.url) if article.url else "",
        source=str(article.source) if article.source else "",
        source_name=str(article.source_name) if article.source_name else "",
        author=str(article.author) if article.author else None,
        publish_time=article.publish_time,
        crawl_time=article.crawl_time if article.crawl_time else datetime.now(),
        category=str(article.category) if article.category else None,
        tags=str(article.tags) if article.tags else None,
        summary=str(article.summary) if article.summary else None,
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
