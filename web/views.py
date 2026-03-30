"""
Web视图和API路由
"""

import json
import logging
from datetime import datetime, timedelta

from flask import Blueprint, render_template, jsonify, request
from sqlalchemy import func

from database.models import (
    get_db_session, NewsArticle, SentimentAnalysis, 
    Keyword, CrawlLog, DailyStats
)
from spiders import get_all_spiders
from config.settings import Config

logger = logging.getLogger(__name__)

# 创建蓝图
main_bp = Blueprint("main", __name__)
api_bp = Blueprint("api", __name__)


# ====================
# 页面路由
# ====================

@main_bp.route("/")
def index():
    """首页"""
    return render_template("index.html")


@main_bp.route("/dashboard")
def dashboard():
    """数据大屏"""
    return render_template("dashboard.html")


@main_bp.route("/spiders")
def spiders_page():
    """爬虫管理页面"""
    return render_template("spiders.html")


@main_bp.route("/articles")
def articles_page():
    """文章列表页面"""
    return render_template("articles.html")


@main_bp.route("/analysis")
def analysis_page():
    """分析页面"""
    return render_template("analysis.html")


# ====================
# API路由
# ====================

@api_bp.route("/stats")
def get_stats():
    """获取统计数据"""
    session = get_db_session()
    
    try:
        # 总文章数
        total_articles = session.query(NewsArticle).filter(
            NewsArticle.is_deleted == False
        ).count()
        
        # 今日文章数
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_articles = session.query(NewsArticle).filter(
            NewsArticle.crawl_time >= today
        ).count()
        
        # 情感统计
        sentiment_stats = session.query(
            SentimentAnalysis.overall_sentiment_label,
            func.count(SentimentAnalysis.id)
        ).group_by(SentimentAnalysis.overall_sentiment_label).all()
        
        sentiment_data = {label: count for label, count in sentiment_stats}
        
        # 来源统计
        source_stats = session.query(
            NewsArticle.source,
            func.count(NewsArticle.id)
        ).group_by(NewsArticle.source).all()
        
        source_data = {source: count for source, count in source_stats}
        
        return jsonify({
            "success": True,
            "data": {
                "total_articles": total_articles,
                "today_articles": today_articles,
                "sentiment": sentiment_data,
                "sources": source_data,
            }
        })
        
    except Exception as e:
        logger.error(f"获取统计失败: {e}")
        return jsonify({"success": False, "error": str(e)})
    finally:
        session.close()


@api_bp.route("/spiders")
def get_spiders():
    """获取爬虫列表"""
    spiders = get_all_spiders()
    
    spider_list = []
    for name, spider_class in spiders.items():
        spider_list.append({
            "name": name,
            "source_name": spider_class.source_name,
            "enabled": Config.NEWS_SOURCES.SOURCES.get(name, {}).get("enabled", False),
            "description": f"爬取{spider_class.source_name}的新闻数据",
        })
    
    return jsonify({
        "success": True,
        "data": spider_list,
    })


@api_bp.route("/spiders/run", methods=["POST"])
def run_spider():
    """启动爬虫"""
    data = request.get_json()
    spider_name = data.get("spider")
    
    if not spider_name:
        return jsonify({"success": False, "error": "未指定爬虫"})
    
    # TODO: 实现爬虫启动逻辑
    # 可以使用CrawlerProcess或CrawlerRunner
    
    logger.info(f"启动爬虫: {spider_name}")
    
    return jsonify({
        "success": True,
        "message": f"爬虫 {spider_name} 已启动",
    })


@api_bp.route("/articles")
def get_articles():
    """获取文章列表"""
    session = get_db_session()
    
    try:
        # 分页参数
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        source = request.args.get("source")
        sentiment = request.args.get("sentiment")
        
        # 构建查询
        query = session.query(NewsArticle).filter(
            NewsArticle.is_deleted == False
        )
        
        if source:
            query = query.filter(NewsArticle.source == source)
        
        if sentiment:
            query = query.join(SentimentAnalysis).filter(
                SentimentAnalysis.overall_sentiment_label == sentiment
            )
        
        # 排序和分页
        total = query.count()
        articles = query.order_by(NewsArticle.crawl_time.desc()).offset(
            (page - 1) * per_page
        ).limit(per_page).all()
        
        # 格式化数据
        data = []
        for article in articles:
            item = {
                "id": article.id,
                "title": article.title,
                "source": article.source,
                "source_name": article.source_name,
                "publish_time": article.publish_time.strftime("%Y-%m-%d %H:%M") if article.publish_time else None,
                "crawl_time": article.crawl_time.strftime("%Y-%m-%d %H:%M"),
                "sentiment": None,
            }
            
            # 获取情感
            if article.sentiment:
                item["sentiment"] = {
                    "label": article.sentiment.overall_sentiment_label,
                    "score": article.sentiment.overall_sentiment_score,
                }
            
            data.append(item)
        
        return jsonify({
            "success": True,
            "data": {
                "items": data,
                "total": total,
                "page": page,
                "per_page": per_page,
            }
        })
        
    except Exception as e:
        logger.error(f"获取文章列表失败: {e}")
        return jsonify({"success": False, "error": str(e)})
    finally:
        session.close()


@api_bp.route("/articles/<int:article_id>")
def get_article(article_id):
    """获取文章详情"""
    session = get_db_session()
    
    try:
        article = session.query(NewsArticle).get(article_id)
        
        if not article:
            return jsonify({"success": False, "error": "文章不存在"})
        
        data = {
            "id": article.id,
            "url": article.url,
            "title": article.title,
            "content": article.content,
            "summary": article.summary,
            "source": article.source,
            "source_name": article.source_name,
            "author": article.author,
            "publish_time": article.publish_time.strftime("%Y-%m-%d %H:%M") if article.publish_time else None,
            "category": article.category,
            "tags": article.tags,
        }
        
        # 情感分析
        if article.sentiment:
            data["sentiment"] = {
                "title_score": article.sentiment.title_sentiment_score,
                "title_label": article.sentiment.title_sentiment_label,
                "content_score": article.sentiment.content_sentiment_score,
                "content_label": article.sentiment.content_sentiment_label,
                "overall_score": article.sentiment.overall_sentiment_score,
                "overall_label": article.sentiment.overall_sentiment_label,
            }
        
        # 关键词
        data["keywords"] = [
            {"word": k.keyword, "weight": k.weight}
            for k in article.keywords
        ]
        
        return jsonify({
            "success": True,
            "data": data,
        })
        
    except Exception as e:
        logger.error(f"获取文章详情失败: {e}")
        return jsonify({"success": False, "error": str(e)})
    finally:
        session.close()


@api_bp.route("/sentiment/trend")
def get_sentiment_trend():
    """获取情感趋势"""
    session = get_db_session()
    
    try:
        # 最近7天
        days = request.args.get("days", 7, type=int)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 查询每日情感统计
        daily_stats = session.query(DailyStats).filter(
            DailyStats.date >= start_date.strftime("%Y-%m-%d")
        ).order_by(DailyStats.date).all()
        
        data = []
        for stat in daily_stats:
            data.append({
                "date": stat.date,
                "positive": stat.positive_count,
                "negative": stat.negative_count,
                "neutral": stat.neutral_count,
                "avg_sentiment": stat.avg_sentiment,
            })
        
        return jsonify({
            "success": True,
            "data": data,
        })
        
    except Exception as e:
        logger.error(f"获取情感趋势失败: {e}")
        return jsonify({"success": False, "error": str(e)})
    finally:
        session.close()


@api_bp.route("/keywords/hot")
def get_hot_keywords():
    """获取热门关键词"""
    session = get_db_session()
    
    try:
        # 最近7天
        days = request.args.get("days", 7, type=int)
        since = datetime.now() - timedelta(days=days)
        
        # 查询热门关键词
        hot_keywords = session.query(
            Keyword.keyword,
            func.count(Keyword.id).label("count"),
            func.avg(Keyword.weight).label("avg_weight"),
        ).join(NewsArticle).filter(
            NewsArticle.crawl_time >= since
        ).group_by(Keyword.keyword).order_by(
            func.count(Keyword.id).desc()
        ).limit(50).all()
        
        data = [
            {
                "word": word,
                "count": count,
                "weight": round(avg_weight, 4),
            }
            for word, count, avg_weight in hot_keywords
        ]
        
        return jsonify({
            "success": True,
            "data": data,
        })
        
    except Exception as e:
        logger.error(f"获取热门关键词失败: {e}")
        return jsonify({"success": False, "error": str(e)})
    finally:
        session.close()
