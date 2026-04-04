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


@router.get("/mining/anomalies", response_model=ResponseModel[Dict])
async def detect_anomalies(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db_session)
):
    """
    异常事件检测 - 图表优化版
    
    检测规则优化:
    1. 文章数异常: 使用IQR(四分位距)方法，更稳健
    2. 情感突变: 使用Z-score检测，考虑波动率
    3. 关键词突现: 使用TF-IDF思想，考虑全局稀有度
    
    返回:
    - scatter_data: 散点图数据，适合可视化展示
    - timeline_data: 时间线数据，用于详情列表
    - stats: 统计概览
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days + 7)  # 多取7天作为基准
    
    # 获取每日统计数据
    daily_stats = []
    current = start_date
    
    while current <= end_date:
        day_start = current.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)
        
        # 统计当日文章
        article_count = (
            db.query(NewsArticle.id)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .count()
        )
        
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
        neg_count = sum(1 for s in sentiment_stats if s.overall_sentiment_label == 'negative')
        total_sentiment = len(sentiment_stats)
        pos_ratio = pos_count / total_sentiment if total_sentiment > 0 else 0.5
        neg_ratio = neg_count / total_sentiment if total_sentiment > 0 else 0.5
        
        # 统计当日关键词（Top 20）
        top_keywords = (
            db.query(Keyword.keyword, func.count(Keyword.id).label("count"))
            .join(NewsArticle)
            .filter(
                NewsArticle.crawl_time >= day_start,
                NewsArticle.crawl_time < day_end,
                NewsArticle.is_deleted == False
            )
            .group_by(Keyword.keyword)
            .order_by(func.count(Keyword.id).desc())
            .limit(20)
            .all()
        )
        keyword_counts = {kw: count for kw, count in top_keywords}
        
        daily_stats.append({
            "date": current.strftime("%Y-%m-%d"),
            "timestamp": int(current.timestamp() * 1000),  # 用于图表的毫秒时间戳
            "article_count": article_count,
            "positive_ratio": pos_ratio,
            "negative_ratio": neg_ratio,
            "sentiment_score": pos_ratio - neg_ratio,  # -1 到 1，正值乐观
            "keyword_counts": keyword_counts
        })
        
        current += timedelta(days=1)
    
    # 分析窗口
    recent_stats = daily_stats[-days:]
    baseline_stats = daily_stats[:-days] if len(daily_stats) > days else daily_stats[:-1]  # 至少留1天
    
    if len(baseline_stats) < 1:  # 降低要求，至少1天基线即可
        return ResponseModel(data={
            "scatter_data": [],
            "timeline_data": [],
            "stats": {"total": 0, "high": 0, "medium": 0, "days_analyzed": days, "baseline_days": 0}
        })
    
    # 计算基准统计量（使用IQR方法更稳健）
    baseline_counts = sorted([s["article_count"] for s in baseline_stats])
    n = len(baseline_counts)
    
    # 基线数据不足时使用默认值
    if n < 3:
        # 使用绝对阈值作为异常判断标准
        q1 = min(baseline_counts) if n > 0 else 10
        q3 = max(baseline_counts) if n > 0 else 50
        iqr = max(5, q3 - q1)  # 最小IQR为5
        count_median = baseline_counts[n // 2] if n > 0 else 30
    else:
        q1 = baseline_counts[n // 4] if n >= 4 else baseline_counts[0]
        q3 = baseline_counts[3 * n // 4] if n >= 4 else baseline_counts[-1]
        iqr = q3 - q1
        count_median = baseline_counts[n // 2]
    
    # 计算情感波动率基准
    sentiment_changes = []
    for i in range(1, len(baseline_stats)):
        change = abs(baseline_stats[i]["sentiment_score"] - baseline_stats[i-1]["sentiment_score"])
        sentiment_changes.append(change)
    avg_sentiment_volatility = sum(sentiment_changes) / len(sentiment_changes) if sentiment_changes else 0.2
    
    # 关键词全局统计（用于突现检测）
    global_keyword_total = defaultdict(int)
    for s in baseline_stats:
        for kw, count in s["keyword_counts"].items():
            global_keyword_total[kw] += count
    
    total_keyword_occurrences = sum(global_keyword_total.values())
    
    # 异常检测
    scatter_data = []  # 散点图数据
    timeline_data = []  # 时间线数据
    
    for i, stat in enumerate(recent_stats):
        date_str = stat["date"]
        has_anomaly = False
        anomaly_score = 0
        anomaly_types = []
        
        # 规则1: 文章数异常（使用IQR方法）
        count_upper = q3 + 1.5 * iqr
        count_lower = max(0, q1 - 1.5 * iqr)
        
        if stat["article_count"] > count_upper:
            severity = "high" if stat["article_count"] > q3 + 3 * iqr else "medium"
            deviation = (stat["article_count"] - count_median) / (iqr + 1)
            anomaly_score += min(100, deviation * 20)
            anomaly_types.append("article_spike")
            has_anomaly = True
            
            scatter_data.append({
                "date": date_str,
                "timestamp": stat["timestamp"],
                "type": "article_spike",
                "type_name": "文章数突增",
                "severity": severity,
                "severity_score": 3 if severity == "high" else 2,
                "value": stat["article_count"],
                "expected": count_median,
                "deviation": round((stat["article_count"] - count_median) / max(count_median, 1), 2),
                "description": f"文章数 {stat['article_count']} 篇，超过正常范围上限 {count_upper:.0f} 篇",
                "y_axis": 1,  # 用于图表分层显示
                "symbolSize": min(30, 10 + stat["article_count"] * 0.5)
            })
        elif stat["article_count"] < count_lower and count_lower > 0:
            # 文章数骤降也是异常
            severity = "medium"
            anomaly_score += 15
            anomaly_types.append("article_drop")
            has_anomaly = True
            
            scatter_data.append({
                "date": date_str,
                "timestamp": stat["timestamp"],
                "type": "article_drop",
                "type_name": "文章数骤降",
                "severity": severity,
                "severity_score": 2,
                "value": stat["article_count"],
                "expected": count_median,
                "deviation": round((count_median - stat["article_count"]) / max(count_median, 1), 2),
                "description": f"文章数 {stat['article_count']} 篇，低于正常范围下限 {count_lower:.0f} 篇",
                "y_axis": 1,
                "symbolSize": 15
            })
        
        # 规则2: 情感突变（使用Z-score思想）
        if i > 0:
            prev_sentiment = recent_stats[i-1]["sentiment_score"]
            curr_sentiment = stat["sentiment_score"]
            sentiment_change = abs(curr_sentiment - prev_sentiment)
            
            # 如果变化超过平均波动率的2倍，认为是异常
            if sentiment_change > avg_sentiment_volatility * 2 and sentiment_change > 0.15:
                severity = "high" if sentiment_change > avg_sentiment_volatility * 4 else "medium"
                change_direction = "转乐观" if curr_sentiment > prev_sentiment else "转悲观"
                
                anomaly_score += min(100, sentiment_change * 100)
                anomaly_types.append("sentiment_shift")
                has_anomaly = True
                
                scatter_data.append({
                    "date": date_str,
                    "timestamp": stat["timestamp"],
                    "type": "sentiment_shift",
                    "type_name": f"情感突变({change_direction})",
                    "severity": severity,
                    "severity_score": 3 if severity == "high" else 2,
                    "value": round(curr_sentiment, 2),
                    "expected": round(prev_sentiment, 2),
                    "deviation": round(sentiment_change, 2),
                    "description": f"情感得分从 {prev_sentiment:+.2f} 变为 {curr_sentiment:+.2f}，{change_direction}",
                    "y_axis": 2,
                    "symbolSize": min(30, 15 + sentiment_change * 30)
                })
        
        # 规则3: 关键词突现（使用TF-IDF思想）
        for kw, count in stat["keyword_counts"].items():
            # 全局频率
            global_count = global_keyword_total.get(kw, 0)
            
            # 突现检测逻辑
            if global_count == 0:
                # 新出现的关键词（历史未出现）
                if count >= 2:  # 至少出现2次视为突现
                    severity = "high" if count >= 5 else "medium"
                    anomaly_score += min(50, count * 10)
                    has_anomaly = True
                    
                    scatter_data.append({
                        "date": date_str,
                        "timestamp": stat["timestamp"],
                        "type": "keyword_burst",
                        "type_name": f"新词突现: {kw}",
                        "severity": severity,
                        "severity_score": 3 if severity == "high" else 2,
                        "value": count,
                        "expected": 0,
                        "deviation": count,
                        "description": f"「{kw}」今日首次出现 {count} 次",
                        "y_axis": 3,
                        "symbolSize": min(25, 10 + count * 2),
                        "keyword": kw
                    })
            else:
                # 已有关键词的突现检测
                expected_daily = global_count / len(baseline_stats) if baseline_stats else 1
                
                if count > expected_daily * 3 and count >= 3:  # 至少出现3次且是日常的3倍
                    # 计算突现强度
                    burst_strength = count / (expected_daily + 0.1)
                    
                    # 只报告显著的突现
                    if burst_strength > 2:
                        severity = "high" if burst_strength > 5 else "medium"
                        
                        anomaly_score += min(50, burst_strength * 5)
                        has_anomaly = True
                        
                        scatter_data.append({
                            "date": date_str,
                            "timestamp": stat["timestamp"],
                            "type": "keyword_burst",
                            "type_name": f"关键词突现: {kw}",
                            "severity": severity,
                            "severity_score": 3 if severity == "high" else 2,
                            "value": count,
                            "expected": round(expected_daily, 1),
                            "deviation": round(burst_strength, 1),
                            "description": f"「{kw}」出现 {count} 次，是日常的 {burst_strength:.1f} 倍",
                            "y_axis": 3,
                            "symbolSize": min(25, 10 + burst_strength * 2),
                            "keyword": kw
                        })
        
        # 汇总时间线数据（每天一条，包含所有异常类型）
        if has_anomaly:
            timeline_data.append({
                "date": date_str,
                "timestamp": stat["timestamp"],
                "anomaly_score": round(anomaly_score, 1),
                "types": anomaly_types,
                "article_count": stat["article_count"],
                "sentiment_score": round(stat["sentiment_score"], 2)
            })
    
    # 按时间排序
    scatter_data.sort(key=lambda x: x["timestamp"])
    timeline_data.sort(key=lambda x: x["timestamp"], reverse=True)
    
    # 统计
    high_count = sum(1 for s in scatter_data if s["severity"] == "high")
    medium_count = sum(1 for s in scatter_data if s["severity"] == "medium")
    
    return ResponseModel(data={
        "scatter_data": scatter_data,
        "timeline_data": timeline_data,
        "stats": {
            "total": len(scatter_data),
            "high": high_count,
            "medium": medium_count,
            "days_analyzed": days,
            "baseline_days": len(baseline_stats)
        }
    })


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


@router.get("/mining/author-network", response_model=ResponseModel[Dict])
async def get_author_network(
    days: int = Query(30, ge=7, le=365),
    min_articles: int = Query(2, ge=1, le=10),
    db: Session = Depends(get_db_session)
):
    """
    获取作者关系网络
    
    分析作者之间的合作关系（基于共同关键词）
    """
    since = datetime.now() - timedelta(days=days)
    
    # 获取活跃作者
    authors = (
        db.query(
            NewsArticle.author,
            func.count(NewsArticle.id).label('article_count')
        )
        .filter(
            NewsArticle.crawl_time >= since,
            NewsArticle.is_deleted == False,
            NewsArticle.author != None,
            NewsArticle.author != ''
        )
        .group_by(NewsArticle.author)
        .having(func.count(NewsArticle.id) >= min_articles)
        .all()
    )
    
    author_list = [a.author for a in authors]
    
    # 为每个作者获取关键词
    author_keywords = {}
    for author in author_list:
        keywords = (
            db.query(Keyword.keyword, func.count(Keyword.id).label('count'))
            .join(NewsArticle)
            .filter(
                NewsArticle.author == author,
                NewsArticle.crawl_time >= since,
                NewsArticle.is_deleted == False
            )
            .group_by(Keyword.keyword)
            .order_by(func.count(Keyword.id).desc())
            .limit(10)
            .all()
        )
        author_keywords[author] = {k: c for k, c in keywords}
    
    # 构建网络节点和边
    nodes = []
    edges = []
    
    for author, count in authors:
        nodes.append({
            "id": author,
            "name": author,
            "value": count,
            "symbolSize": min(50, 15 + count * 3)
        })
    
    # 计算作者间的相似度（基于共同关键词）
    for i, author1 in enumerate(author_list):
        for author2 in author_list[i+1:]:
            kw1 = set(author_keywords[author1].keys())
            kw2 = set(author_keywords[author2].keys())
            common = kw1 & kw2
            
            if len(common) >= 2:  # 至少2个共同关键词
                # 计算Jaccard相似度
                similarity = len(common) / len(kw1 | kw2)
                edges.append({
                    "source": author1,
                    "target": author2,
                    "value": round(similarity, 2),
                    "common_keywords": list(common)[:5]
                })
    
    return ResponseModel(data={
        "nodes": nodes,
        "edges": edges,
        "total_authors": len(nodes),
        "connections": len(edges)
    })


@router.get("/mining/reading-patterns", response_model=ResponseModel[Dict])
async def get_reading_patterns(
    days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db_session)
):
    """
    阅读模式分析
    
    分析阅读时间、字数与阅读量的关系
    """
    since = datetime.now() - timedelta(days=days)
    
    # 按字数分组统计
    word_ranges = [
        (0, 500, '短文(<500字)'),
        (500, 1000, '中等(500-1000字)'),
        (1000, 2000, '长文(1000-2000字)'),
        (2000, 999999, '深度(>2000字)')
    ]
    
    result = []
    for min_w, max_w, label in word_ranges:
        stats = (
            db.query(
                func.count(NewsArticle.id).label('count'),
                func.avg(NewsArticle.view_count).label('avg_views'),
                func.avg(NewsArticle.read_time).label('avg_read_time')
            )
            .filter(
                NewsArticle.crawl_time >= since,
                NewsArticle.is_deleted == False,
                NewsArticle.word_count >= min_w,
                NewsArticle.word_count < max_w
            )
            .first()
        )
        
        result.append({
            "range": label,
            "count": stats[0] or 0,
            "avg_views": round(float(stats[1] or 0), 0),
            "avg_read_time": round(float(stats[2] or 0), 1)
        })
    
    # 阅读时间与阅读量的相关性
    time_groups = [
        (0, 2, '快速(<2分钟)'),
        (2, 5, '中等(2-5分钟)'),
        (5, 10, '深度(5-10分钟)'),
        (10, 999, '精读(>10分钟)')
    ]
    
    time_result = []
    for min_t, max_t, label in time_groups:
        stats = (
            db.query(
                func.count(NewsArticle.id).label('count'),
                func.avg(NewsArticle.view_count).label('avg_views'),
                func.avg(SentimentAnalysis.overall_sentiment_score).label('avg_sentiment')
            )
            .outerjoin(SentimentAnalysis)
            .filter(
                NewsArticle.crawl_time >= since,
                NewsArticle.is_deleted == False,
                NewsArticle.read_time >= min_t,
                NewsArticle.read_time < max_t
            )
            .first()
        )
        
        time_result.append({
            "range": label,
            "count": stats[0] or 0,
            "avg_views": round(float(stats[1] or 0), 0),
            "avg_sentiment": round(float(stats[2] or 0.5), 2)
        })
    
    return ResponseModel(data={
        "word_length_analysis": result,
        "read_time_analysis": time_result
    })


@router.get("/mining/geo-sentiment", response_model=ResponseModel[List[Dict]])
async def get_geo_sentiment_analysis(
    days: int = Query(30, ge=7, le=90),
    db: Session = Depends(get_db_session)
):
    """
    地域情感分析
    
    分析不同地域的情感分布
    """
    since = datetime.now() - timedelta(days=days)
    
    geo_data = (
        db.query(
            NewsArticle.location,
            func.count(NewsArticle.id).label('count'),
            func.avg(SentimentAnalysis.overall_sentiment_score).label('avg_sentiment'),
            func.sum(func.case([(SentimentAnalysis.overall_sentiment_label == 'positive', 1)], else_=0)).label('positive'),
            func.sum(func.case([(SentimentAnalysis.overall_sentiment_label == 'negative', 1)], else_=0)).label('negative'),
            func.sum(func.case([(SentimentAnalysis.overall_sentiment_label == 'neutral', 1)], else_=0)).label('neutral')
        )
        .outerjoin(SentimentAnalysis)
        .filter(
            NewsArticle.crawl_time >= since,
            NewsArticle.is_deleted == False,
            NewsArticle.location != None,
            NewsArticle.location != ''
        )
        .group_by(NewsArticle.location)
        .having(func.count(NewsArticle.id) >= 2)
        .order_by(func.count(NewsArticle.id).desc())
        .limit(15)
        .all()
    )
    
    result = [
        {
            "location": item[0],
            "article_count": item[1],
            "avg_sentiment": round(float(item[2] or 0.5), 2),
            "positive": item[3] or 0,
            "negative": item[4] or 0,
            "neutral": item[5] or 0,
            "sentiment_distribution": {
                "positive": round((item[3] or 0) / item[1] * 100, 1),
                "negative": round((item[4] or 0) / item[1] * 100, 1),
                "neutral": round((item[5] or 0) / item[1] * 100, 1)
            }
        }
        for item in geo_data
    ]
    
    return ResponseModel(data=result)
