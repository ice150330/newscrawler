"""
数据挖掘相关 API
提供深度数据分析功能：舆情指数、关键词共现、异常检测
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from collections import defaultdict
import math

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import (
    get_db_session, 
    NewsArticle, 
    SentimentAnalysis, 
    Keyword,
    DailyStats
)
from api.schemas import ResponseModel
from database.stats_updater import update_daily_stats

router = APIRouter()


@router.get("/mining/sentiment-indices", response_model=ResponseModel[List[Dict]])
async def get_sentiment_indices(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db_session)
):
    """
    获取舆情指数趋势数据
    
    指数说明:
    - 焦虑指数: 基于负面文章占比和负面情感强度计算
    - 乐观指数: 基于正面文章占比和正面情感强度计算
    - 关注指数: 基于文章数量和增长率计算
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # 查询每日数据
    daily_data = []
    current = start_date
    
    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        day_start = current.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        # 获取当日文章及情感数据
        articles = (
            db.query(
                NewsArticle.id,
                SentimentAnalysis.overall_sentiment_label,
                SentimentAnalysis.overall_sentiment_score
            )
            .outerjoin(SentimentAnalysis)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .all()
        )
        
        if not articles:
            daily_data.append({
                "date": date_str,
                "anxiety_index": 0,
                "optimism_index": 0,
                "attention_index": 0,
                "article_count": 0
            })
            current += timedelta(days=1)
            continue
        
        # 统计情感分布
        total = len(articles)
        positive = [a for a in articles if a.overall_sentiment_label == 'positive']
        negative = [a for a in articles if a.overall_sentiment_label == 'negative']
        neutral = [a for a in articles if a.overall_sentiment_label == 'neutral']
        
        pos_count = len(positive)
        neg_count = len(negative)
        neu_count = len(neutral)
        
        # 计算平均情感强度
        pos_strength = sum([a.overall_sentiment_score or 0.5 for a in positive]) / pos_count if pos_count > 0 else 0
        neg_strength = sum([a.overall_sentiment_score or 0.5 for a in negative]) / neg_count if neg_count > 0 else 0
        
        # 计算焦虑指数 (0-100)
        neg_ratio = neg_count / total if total > 0 else 0
        anxiety_index = min(100, neg_ratio * 80 + (1 - neg_strength) * 40)
        
        # 计算乐观指数 (0-100)
        pos_ratio = pos_count / total if total > 0 else 0
        optimism_index = min(100, pos_ratio * 80 + pos_strength * 40)
        
        # 计算关注指数 (0-100)
        # 基础关注度 + 增长因子
        base_attention = min(50, math.log(total + 1) * 15)
        attention_index = min(100, base_attention + 20)  # 简化计算
        
        daily_data.append({
            "date": date_str,
            "anxiety_index": round(anxiety_index, 1),
            "optimism_index": round(optimism_index, 1),
            "attention_index": round(attention_index, 1),
            "article_count": total,
            "positive_count": pos_count,
            "negative_count": neg_count,
            "neutral_count": neu_count
        })
        
        current += timedelta(days=1)
    
    return ResponseModel(data=daily_data)


@router.get("/mining/keyword-cooccurrence", response_model=ResponseModel[Dict])
async def get_keyword_cooccurrence(
    days: int = Query(7, ge=1, le=30),
    min_cooccurrence: int = Query(1, ge=1, le=10),
    max_nodes: int = Query(50, ge=10, le=100),
    db: Session = Depends(get_db_session)
):
    """
    获取关键词共现网络数据
    
    参数:
    - days: 统计最近几天的数据
    - min_cooccurrence: 最小共现次数阈值
    - max_nodes: 最大节点数量
    
    返回:
    - nodes: 节点列表（关键词）
    - edges: 边列表（共现关系）
    """
    since = datetime.now() - timedelta(days=days)
    
    # 1. 获取指定时间范围内的所有关键词及其文章ID
    keywords_data = (
        db.query(
            Keyword.keyword,
            Keyword.article_id,
            Keyword.weight
        )
        .join(NewsArticle)
        .filter(
            NewsArticle.crawl_time >= since,
            NewsArticle.is_deleted == False
        )
        .all()
    )
    
    if not keywords_data:
        return ResponseModel(data={"nodes": [], "edges": []})
    
    # 2. 构建文章-关键词映射
    article_keywords = defaultdict(list)
    keyword_freq = defaultdict(float)
    
    for kw, article_id, weight in keywords_data:
        article_keywords[article_id].append(kw)
        keyword_freq[kw] += weight or 1.0
    
    # 3. 计算共现矩阵
    cooccurrence = defaultdict(int)
    
    for article_id, kws in article_keywords.items():
        # 只取每篇文章的前10个关键词（避免过长文章噪音）
        kws = kws[:10]
        for i, kw1 in enumerate(kws):
            for kw2 in kws[i+1:]:
                if kw1 != kw2:
                    pair = tuple(sorted([kw1, kw2]))
                    cooccurrence[pair] += 1
    
    # 4. 筛选高频关键词作为节点
    top_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)[:max_nodes]
    top_keyword_set = {kw for kw, _ in top_keywords}
    
    # 5. 构建节点列表
    nodes = []
    keyword_sentiment = {}  # 缓存关键词情感
    
    for kw, freq in top_keywords:
        # 查询该关键词关联文章的情感倾向
        sentiment_data = (
            db.query(SentimentAnalysis.overall_sentiment_label)
            .join(Keyword, Keyword.article_id == SentimentAnalysis.article_id)
            .filter(Keyword.keyword == kw)
            .limit(10)
            .all()
        )
        
        pos = sum(1 for s in sentiment_data if s.overall_sentiment_label == 'positive')
        neg = sum(1 for s in sentiment_data if s.overall_sentiment_label == 'negative')
        neu = sum(1 for s in sentiment_data if s.overall_sentiment_label == 'neutral')
        
        # 确定主导情感
        if pos > neg and pos > neu:
            sentiment = 'positive'
            color = '#52c41a'
        elif neg > pos and neg > neu:
            sentiment = 'negative'
            color = '#f5222d'
        else:
            sentiment = 'neutral'
            color = '#faad14'
        
        keyword_sentiment[kw] = sentiment
        
        nodes.append({
            "id": kw,
            "name": kw,
            "value": round(freq, 2),
            "symbolSize": min(50, 10 + math.log(freq + 1) * 8),
            "sentiment": sentiment,
            "itemStyle": {"color": color}
        })
    
    # 6. 构建边列表
    edges = []
    for (kw1, kw2), count in cooccurrence.items():
        if kw1 in top_keyword_set and kw2 in top_keyword_set and count >= min_cooccurrence:
            edges.append({
                "source": kw1,
                "target": kw2,
                "value": count,
                "lineStyle": {
                    "width": min(10, 1 + count * 0.5),
                    "curveness": 0.2
                }
            })
    
    return ResponseModel(data={
        "nodes": nodes,
        "edges": edges,
        "total_keywords": len(keyword_freq),
        "filtered_keywords": len(nodes),
        "total_edges": len(edges)
    })


@router.get("/mining/anomalies", response_model=ResponseModel[List[Dict]])
async def detect_anomalies(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db_session)
):
    """
    异常事件检测
    
    检测规则:
    1. 文章数突增: 当日文章数 > 近7日均值 + 2倍标准差
    2. 情感极性突变: 正面率单日变化 > 30%
    3. 关键词突现: 某词当日频次较前7天均值增长 > 500%
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days + 7)  # 多取7天作为基准
    
    anomalies = []
    
    # 获取每日统计数据
    daily_stats = []
    current = start_date
    
    while current <= end_date:
        day_start = current.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        # 统计当日文章
        articles = (
            db.query(NewsArticle.id)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .all()
        )
        article_count = len(articles)
        
        # 统计当日情感
        sentiment_stats = (
            db.query(SentimentAnalysis.overall_sentiment_label)
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .all()
        )
        
        pos_count = sum(1 for s in sentiment_stats if s.overall_sentiment_label == 'positive')
        total_sentiment = len(sentiment_stats)
        pos_ratio = pos_count / total_sentiment if total_sentiment > 0 else 0
        
        # 统计当日关键词
        keywords = (
            db.query(Keyword.keyword)
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .all()
        )
        keyword_counts = defaultdict(int)
        for k in keywords:
            keyword_counts[k.keyword] += 1
        
        daily_stats.append({
            "date": current.strftime("%Y-%m-%d"),
            "article_count": article_count,
            "positive_ratio": pos_ratio,
            "keyword_counts": dict(keyword_counts)
        })
        
        current += timedelta(days=1)
    
    # 只分析最近days天的异常
    recent_stats = daily_stats[-days:]
    baseline_stats = daily_stats[:-days] if len(daily_stats) > days else daily_stats
    
    if len(baseline_stats) < 3:
        # 数据不足，跳过异常检测
        return ResponseModel(data=[])
    
    # 计算基准统计量
    baseline_article_counts = [s["article_count"] for s in baseline_stats]
    baseline_mean = sum(baseline_article_counts) / len(baseline_article_counts)
    baseline_std = math.sqrt(sum((x - baseline_mean) ** 2 for x in baseline_article_counts) / len(baseline_article_counts))
    
    # 关键词基准频率
    baseline_keywords = defaultdict(list)
    for s in baseline_stats:
        for kw, count in s["keyword_counts"].items():
            baseline_keywords[kw].append(count)
    
    baseline_keyword_avg = {kw: sum(counts) / len(counts) for kw, counts in baseline_keywords.items()}
    
    # 检测每一天的异常
    for i, stat in enumerate(recent_stats):
        date_str = stat["date"]
        
        # 规则1: 文章数突增
        if baseline_std > 0 and stat["article_count"] > baseline_mean + 2 * baseline_std:
            anomalies.append({
                "date": date_str,
                "type": "article_spike",
                "type_name": "文章数突增",
                "severity": "high" if stat["article_count"] > baseline_mean + 3 * baseline_std else "medium",
                "description": f"当日文章数 {stat['article_count']} 篇，较近期均值 {baseline_mean:.0f} 篇增长 {((stat['article_count'] - baseline_mean) / baseline_mean * 100):.0f}%",
                "value": stat["article_count"],
                "expected": round(baseline_mean, 1)
            })
        
        # 规则2: 情感极性突变（与前一日对比）
        if i > 0:
            prev_ratio = recent_stats[i-1]["positive_ratio"]
            curr_ratio = stat["positive_ratio"]
            if prev_ratio > 0 and abs(curr_ratio - prev_ratio) > 0.3:
                change_type = "下降" if curr_ratio < prev_ratio else "上升"
                anomalies.append({
                    "date": date_str,
                    "type": "sentiment_shift",
                    "type_name": "情感突变",
                    "severity": "high",
                    "description": f"正面情感占比{change_type} {abs(curr_ratio - prev_ratio) * 100:.0f}%，从前一日的 {prev_ratio * 100:.0f}% 变为 {curr_ratio * 100:.0f}%",
                    "value": round(curr_ratio, 2),
                    "expected": round(prev_ratio, 2)
                })
        
        # 规则3: 关键词突现
        for kw, count in stat["keyword_counts"].items():
            baseline_avg = baseline_keyword_avg.get(kw, 0.1)  # 避免除0
            if baseline_avg > 0 and count > baseline_avg * 6:  # 增长500%
                anomalies.append({
                    "date": date_str,
                    "type": "keyword_burst",
                    "type_name": "关键词突现",
                    "severity": "medium",
                    "description": f"关键词「{kw}」当日出现 {count} 次，较近期均值增长 {((count - baseline_avg) / baseline_avg * 100):.0f}%",
                    "value": count,
                    "expected": round(baseline_avg, 1),
                    "keyword": kw
                })
    
    # 按严重程度和时间排序
    severity_order = {"high": 0, "medium": 1, "low": 2}
    anomalies.sort(key=lambda x: (severity_order.get(x["severity"], 3), x["date"]), reverse=True)
    
    return ResponseModel(data=anomalies)


@router.post("/mining/update-indices", response_model=ResponseModel)
async def trigger_indices_update(days: int = Query(7, ge=1, le=30)):
    """
    手动触发舆情指数计算更新
    
    这会更新DailyStats表中的焦虑/乐观/关注指数
    """
    try:
        # 触发stats_updater更新
        from database.stats_updater import update_all_stats
        results = update_all_stats(days)
        
        return ResponseModel(
            data={"updated_days": len(results)},
            message=f"成功更新 {len(results)} 天的统计数据"
        )
    except Exception as e:
        return ResponseModel(success=False, message=f"更新失败: {str(e)}")


@router.get("/mining/articles-by-keyword", response_model=ResponseModel[List[Dict]])
async def get_articles_by_keyword(
    keyword: str = Query(..., min_length=1),
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    """
    根据关键词查询相关文章
    
    用于共现网络节点点击下钻
    """
    since = datetime.now() - timedelta(days=days)
    
    articles = (
        db.query(
            NewsArticle.id,
            NewsArticle.title,
            NewsArticle.source_name,
            NewsArticle.crawl_time,
            SentimentAnalysis.overall_sentiment_label
        )
        .join(Keyword)
        .outerjoin(SentimentAnalysis)
        .filter(
            Keyword.keyword == keyword,
            NewsArticle.crawl_time >= since,
            NewsArticle.is_deleted == False
        )
        .order_by(NewsArticle.crawl_time.desc())
        .limit(limit)
        .all()
    )
    
    data = [
        {
            "id": a.id,
            "title": a.title,
            "source": a.source_name or "未知来源",
            "crawl_time": a.crawl_time.isoformat() if a.crawl_time else None,
            "sentiment": a.overall_sentiment_label or "unknown"
        }
        for a in articles
    ]
    
    return ResponseModel(data=data)
