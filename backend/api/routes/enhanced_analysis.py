"""
增强版数据分析 API
充分利用数据库中所有字段
"""

from fastapi import APIRouter, Query
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy import func, desc, asc, distinct

from api.schemas import ResponseModel
from database.models import (
    session_scope, NewsArticle, SentimentAnalysis, 
    Keyword, DailyStats
)

router = APIRouter()


@router.get("/analysis/geo-distribution", response_model=ResponseModel)
async def get_geo_distribution(days: int = Query(30, ge=1, le=365)):
    """
    获取新闻地域分布统计
    """
    start_date = datetime.now() - timedelta(days=days)
    
    with session_scope() as session:
        # 按地理位置分组统计
        geo_stats = (
            session.query(
                NewsArticle.location,
                func.count(NewsArticle.id).label('count'),
                func.avg(SentimentAnalysis.overall_sentiment_score).label('avg_sentiment')
            )
            .outerjoin(SentimentAnalysis)
            .filter(
                NewsArticle.crawl_time >= start_date,
                NewsArticle.is_deleted == False,
                NewsArticle.location != None,
                NewsArticle.location != ''
            )
            .group_by(NewsArticle.location)
            .order_by(desc('count'))
            .limit(20)
            .all()
        )
        
        result = [
            {
                'location': loc or '未知',
                'count': count,
                'avg_sentiment': round(float(avg_sent) if avg_sent else 0.5, 2)
            }
            for loc, count, avg_sent in geo_stats
        ]
        
        return ResponseModel(data={
            'distribution': result,
            'total_locations': len(result)
        })


@router.get("/analysis/author-stats", response_model=ResponseModel)
async def get_author_stats(limit: int = Query(20, ge=1, le=100)):
    """
    获取作者/来源统计排行
    """
    with session_scope() as session:
        # 作者发文统计
        author_stats = (
            session.query(
                NewsArticle.author,
                func.count(NewsArticle.id).label('article_count'),
                func.sum(NewsArticle.view_count).label('total_views'),
                func.avg(NewsArticle.word_count).label('avg_word_count')
            )
            .filter(
                NewsArticle.is_deleted == False,
                NewsArticle.author != None,
                NewsArticle.author != ''
            )
            .group_by(NewsArticle.author)
            .order_by(desc('article_count'))
            .limit(limit)
            .all()
        )
        
        result = [
            {
                'author': author or '未知',
                'article_count': count,
                'total_views': int(views or 0),
                'avg_word_count': int(avg_words or 0)
            }
            for author, count, views, avg_words in author_stats
        ]
        
        return ResponseModel(data=result)


@router.get("/analysis/tag-cloud", response_model=ResponseModel)
async def get_tag_cloud(limit: int = Query(50, ge=10, le=200)):
    """
    获取标签云数据
    """
    with session_scope() as session:
        # 从tags字段提取并统计
        from sqlalchemy import text
        
        # 使用原生SQL统计标签频率
        sql = text("""
            SELECT 
                SUBSTRING_INDEX(SUBSTRING_INDEX(tags, ',', numbers.n), ',', -1) as tag,
                COUNT(*) as count
            FROM news_articles
            CROSS JOIN (
                SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
                UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
            ) numbers
            WHERE tags IS NOT NULL 
              AND tags != ''
              AND is_deleted = 0
              AND CHAR_LENGTH(tags) - CHAR_LENGTH(REPLACE(tags, ',', '')) >= numbers.n - 1
            GROUP BY tag
            HAVING tag != ''
            ORDER BY count DESC
            LIMIT :limit
        """)
        
        result = session.execute(sql, {'limit': limit}).fetchall()
        
        tags = [
            {
                'name': tag.strip(),
                'value': count,
                'weight': count
            }
            for tag, count in result
        ]
        
        return ResponseModel(data=tags)


@router.get("/analysis/category-timeline", response_model=ResponseModel)
async def get_category_timeline(days: int = Query(30, ge=7, le=365)):
    """
    获取分类时间线趋势
    """
    start_date = datetime.now() - timedelta(days=days)
    
    with session_scope() as session:
        # 获取所有分类
        categories = [
            c[0] for c in session.query(distinct(NewsArticle.category))
            .filter(NewsArticle.category != None)
            .all()
        ]
        
        result = {}
        for category in categories:
            daily_data = (
                session.query(
                    func.date(NewsArticle.publish_time).label('date'),
                    func.count(NewsArticle.id).label('count'),
                    func.avg(SentimentAnalysis.overall_sentiment_score).label('sentiment')
                )
                .outerjoin(SentimentAnalysis)
                .filter(
                    NewsArticle.category == category,
                    NewsArticle.publish_time >= start_date,
                    NewsArticle.is_deleted == False
                )
                .group_by(func.date(NewsArticle.publish_time))
                .order_by(asc('date'))
                .all()
            )
            
            result[category] = [
                {
                    'date': str(date),
                    'count': count,
                    'sentiment': round(float(sent) if sent else 0.5, 2)
                }
                for date, count, sent in daily_data
            ]
        
        return ResponseModel(data=result)


@router.get("/analysis/content-stats", response_model=ResponseModel)
async def get_content_stats():
    """
    获取内容统计信息（字数、阅读时间等）
    """
    with session_scope() as session:
        stats = (
            session.query(
                func.avg(NewsArticle.word_count).label('avg_words'),
                func.max(NewsArticle.word_count).label('max_words'),
                func.min(NewsArticle.word_count).label('min_words'),
                func.avg(NewsArticle.read_time).label('avg_read_time'),
                func.avg(NewsArticle.view_count).label('avg_views'),
                func.sum(NewsArticle.view_count).label('total_views'),
                func.count(NewsArticle.id).label('total_articles')
            )
            .filter(NewsArticle.is_deleted == False)
            .first()
        )
        
        # 字数分布
        word_distribution = {
            'short': session.query(NewsArticle).filter(
                NewsArticle.word_count < 500,
                NewsArticle.is_deleted == False
            ).count(),
            'medium': session.query(NewsArticle).filter(
                NewsArticle.word_count >= 500,
                NewsArticle.word_count < 1500,
                NewsArticle.is_deleted == False
            ).count(),
            'long': session.query(NewsArticle).filter(
                NewsArticle.word_count >= 1500,
                NewsArticle.is_deleted == False
            ).count()
        }
        
        return ResponseModel(data={
            'avg_word_count': int(stats[0] or 0),
            'max_word_count': stats[1] or 0,
            'min_word_count': stats[2] or 0,
            'avg_read_time': round(float(stats[3] or 0), 1),
            'avg_views': int(stats[4] or 0),
            'total_views': int(stats[5] or 0),
            'total_articles': stats[6] or 0,
            'word_distribution': word_distribution
        })


@router.get("/analysis/keyword-evolution", response_model=ResponseModel)
async def get_keyword_evolution(
    keyword: str = Query(..., min_length=1),
    days: int = Query(30, ge=7, le=365)
):
    """
    获取指定关键词的演化趋势
    """
    start_date = datetime.now() - timedelta(days=days)
    
    with session_scope() as session:
        # 查找包含关键词的文章
        articles = (
            session.query(
                NewsArticle.id,
                NewsArticle.title,
                NewsArticle.publish_time,
                SentimentAnalysis.overall_sentiment_score,
                SentimentAnalysis.overall_sentiment_label
            )
            .outerjoin(SentimentAnalysis)
            .join(Keyword)
            .filter(
                Keyword.keyword == keyword,
                NewsArticle.publish_time >= start_date,
                NewsArticle.is_deleted == False
            )
            .order_by(NewsArticle.publish_time)
            .all()
        )
        
        result = [
            {
                'id': aid,
                'title': title,
                'date': publish_time.isoformat() if publish_time else None,
                'sentiment_score': round(float(score) if score else 0.5, 2),
                'sentiment_label': label or 'neutral'
            }
            for aid, title, publish_time, score, label in articles
        ]
        
        return ResponseModel(data={
            'keyword': keyword,
            'mentions': len(result),
            'articles': result
        })


@router.get("/analysis/hot-authors", response_model=ResponseModel)
async def get_hot_authors(days: int = Query(7, ge=1, le=30), limit: int = 10):
    """
    获取热门作者排行（基于阅读量和文章数）
    """
    start_date = datetime.now() - timedelta(days=days)
    
    with session_scope() as session:
        hot_authors = (
            session.query(
                NewsArticle.author,
                func.count(NewsArticle.id).label('article_count'),
                func.sum(NewsArticle.view_count).label('total_views'),
                func.avg(SentimentAnalysis.overall_sentiment_score).label('avg_sentiment')
            )
            .outerjoin(SentimentAnalysis)
            .filter(
                NewsArticle.crawl_time >= start_date,
                NewsArticle.is_deleted == False,
                NewsArticle.author != None,
                NewsArticle.author != ''
            )
            .group_by(NewsArticle.author)
            .order_by(desc('total_views'))
            .limit(limit)
            .all()
        )
        
        result = [
            {
                'author': author or '未知',
                'article_count': count,
                'total_views': int(views or 0),
                'avg_sentiment': round(float(sent) if sent else 0.5, 2),
                'hot_score': int((views or 0) * 0.7 + count * 100 * 0.3)  # 热度分数
            }
            for author, count, views, sent in hot_authors
        ]
        
        return ResponseModel(data=result)


@router.get("/analysis/article-detail/{article_id}", response_model=ResponseModel)
async def get_article_detail(article_id: int):
    """
    获取文章详情（包含所有字段）
    """
    with session_scope() as session:
        article = (
            session.query(NewsArticle)
            .filter(
                NewsArticle.id == article_id,
                NewsArticle.is_deleted == False
            )
            .first()
        )
        
        if not article:
            return ResponseModel(success=False, message="文章不存在")
        
        # 获取情感分析
        sentiment = (
            session.query(SentimentAnalysis)
            .filter(SentimentAnalysis.article_id == article_id)
            .first()
        )
        
        # 获取关键词
        keywords = [
            k.keyword for k in 
            session.query(Keyword).filter(Keyword.article_id == article_id).all()
        ]
        
        data = {
            'id': article.id,
            'title': article.title,
            'url': article.url,
            'content': article.content[:1000] if article.content else None,  # 限制长度
            'summary': article.summary,
            'author': article.author,
            'editor': article.editor,
            'origin_source': article.origin_source,
            'publish_time': article.publish_time.isoformat() if article.publish_time else None,
            'category': article.category,
            'subcategory': article.subcategory,
            'tags': article.tags.split(',') if article.tags else [],
            'location': article.location,
            'word_count': article.word_count,
            'read_time': article.read_time,
            'view_count': article.view_count,
            'images': article.images,
            'keywords': keywords,
            'sentiment': {
                'score': sentiment.overall_sentiment_score if sentiment else None,
                'label': sentiment.overall_sentiment_label if sentiment else None
            } if sentiment else None
        }
        
        return ResponseModel(data=data)
