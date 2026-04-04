"""
统计数据更新模块
负责更新每日统计、情感分布等数据
"""

from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import get_db_session, NewsArticle, SentimentAnalysis, DailyStats, Keyword


def update_daily_stats(date_str: Optional[str] = None) -> dict:
    """
    更新指定日期的统计数据
    
    Args:
        date_str: 日期字符串 YYYY-MM-DD，默认为今天
        
    Returns:
        更新后的统计数据
    """
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    session = get_db_session()
    try:
        # 计算日期范围
        start_time = datetime.strptime(date_str, "%Y-%m-%d")
        end_time = start_time + timedelta(days=1)
        
        print(f"[StatsUpdater] 更新 {date_str} 的统计数据...")
        
        # 1. 统计文章数量
        total_count = (
            session.query(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= start_time,
                NewsArticle.crawl_time < end_time,
                NewsArticle.is_deleted == False
            )
            .count()
        )
        
        # 2. 统计情感分布
        sentiment_stats = (
            session.query(
                SentimentAnalysis.overall_sentiment_label,
                func.count(SentimentAnalysis.id)
            )
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= start_time,
                NewsArticle.crawl_time < end_time,
                NewsArticle.is_deleted == False
            )
            .group_by(SentimentAnalysis.overall_sentiment_label)
            .all()
        )
        
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        for label, count in sentiment_stats:
            if label == "positive":
                positive_count = count
            elif label == "negative":
                negative_count = count
            elif label == "neutral":
                neutral_count = count
        
        # 3. 计算平均情感得分
        avg_sentiment = (
            session.query(func.avg(SentimentAnalysis.overall_sentiment_score))
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= start_time,
                NewsArticle.crawl_time < end_time,
                NewsArticle.is_deleted == False
            )
            .scalar()
        ) or 0.5
        
        # 4. 获取热门关键词
        hot_keywords = (
            session.query(
                Keyword.keyword,
                func.count(Keyword.id).label("count")
            )
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= start_time,
                NewsArticle.crawl_time < end_time,
                NewsArticle.is_deleted == False
            )
            .group_by(Keyword.keyword)
            .order_by(func.count(Keyword.id).desc())
            .limit(10)
            .all()
        )
        
        top_keywords = {word: count for word, count in hot_keywords}
        
        # 5. 检查是否已存在记录
        existing = session.query(DailyStats).filter_by(date=date_str).first()
        
        if existing:
            # 更新现有记录
            existing.total_articles = total_count
            existing.positive_count = positive_count
            existing.negative_count = negative_count
            existing.neutral_count = neutral_count
            existing.avg_sentiment = float(avg_sentiment)
            existing.top_keywords = top_keywords
            print(f"[StatsUpdater] 更新现有记录: {date_str}")
        else:
            # 创建新记录
            new_stats = DailyStats(
                date=date_str,
                total_articles=total_count,
                positive_count=positive_count,
                negative_count=negative_count,
                neutral_count=neutral_count,
                avg_sentiment=float(avg_sentiment),
                top_keywords=top_keywords,
            )
            session.add(new_stats)
            print(f"[StatsUpdater] 创建新记录: {date_str}")
        
        session.commit()
        
        result = {
            "date": date_str,
            "total_articles": total_count,
            "positive_count": positive_count,
            "negative_count": negative_count,
            "neutral_count": neutral_count,
            "avg_sentiment": float(avg_sentiment),
        }
        
        print(f"[StatsUpdater] 完成: {result}")
        return result
        
    except Exception as e:
        session.rollback()
        print(f"[StatsUpdater] 错误: {e}")
        raise
    finally:
        session.close()


def update_all_stats(days: int = 7) -> list:
    """
    更新最近 N 天的统计数据
    
    Args:
        days: 天数，默认7天
        
    Returns:
        更新的记录列表
    """
    results = []
    today = datetime.now()
    
    for i in range(days):
        date = today - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        try:
            result = update_daily_stats(date_str)
            results.append(result)
        except Exception as e:
            print(f"[StatsUpdater] 更新 {date_str} 失败: {e}")
    
    return results


def init_daily_stats():
    """初始化统计数据（如果表为空）"""
    session = get_db_session()
    try:
        count = session.query(DailyStats).count()
        if count == 0:
            print("[StatsUpdater] DailyStats 表为空，初始化最近7天数据...")
            update_all_stats(7)
        else:
            print(f"[StatsUpdater] DailyStats 表已有 {count} 条记录")
    finally:
        session.close()


if __name__ == "__main__":
    # 测试
    update_all_stats(7)
