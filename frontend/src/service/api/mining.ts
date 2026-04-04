import request from '../request';
import type { ApiResponse } from '@/typings/api';

// 舆情指数数据
export interface SentimentIndex {
  date: string;
  anxiety_index: number;
  optimism_index: number;
  attention_index: number;
  article_count: number;
  positive_count: number;
  negative_count: number;
  neutral_count: number;
}

// 共现网络节点
export interface NetworkNode {
  id: string;
  name: string;
  value: number;
  symbolSize: number;
  sentiment: 'positive' | 'negative' | 'neutral';
  itemStyle: {
    color: string;
  };
}

// 共现网络边
export interface NetworkEdge {
  source: string;
  target: string;
  value: number;
  lineStyle: {
    width: number;
    curveness: number;
  };
}

// 共现网络数据
export interface CooccurrenceData {
  nodes: NetworkNode[];
  edges: NetworkEdge[];
  total_keywords: number;
  filtered_keywords: number;
  total_edges: number;
}

// 异常事件散点图数据
export interface AnomalyScatterData {
  date: string;
  timestamp: number;
  type: 'article_spike' | 'article_drop' | 'sentiment_shift' | 'keyword_burst';
  type_name: string;
  severity: 'high' | 'medium' | 'low';
  severity_score: number;
  value: number;
  expected: number;
  deviation: number;
  description: string;
  y_axis: number;  // 用于图表分层: 1=文章数, 2=情感, 3=关键词
  symbolSize: number;
  keyword?: string;
}

// 异常事件时间线数据
export interface AnomalyTimelineData {
  date: string;
  timestamp: number;
  anomaly_score: number;
  types: string[];
  article_count: number;
  sentiment_score: number;
}

// 异常检测响应
export interface AnomalyResponse {
  scatter_data: AnomalyScatterData[];
  timeline_data: AnomalyTimelineData[];
  stats: {
    total: number;
    high: number;
    medium: number;
    days_analyzed: number;
    baseline_days: number;
  };
}

// 相关文章
export interface RelatedArticle {
  id: number;
  title: string;
  source: string;
  crawl_time: string;
  sentiment: string;
}

// 获取舆情指数趋势
export function fetchSentimentIndices(days: number = 7): Promise<ApiResponse<SentimentIndex[]>> {
  return request.get('/mining/sentiment-indices', { params: { days } });
}

// 获取关键词共现网络
export function fetchKeywordCooccurrence(
  days: number = 7,
  minCooccurrence: number = 1,
  maxNodes: number = 50
): Promise<ApiResponse<CooccurrenceData>> {
  return request.get('/mining/keyword-cooccurrence', {
    params: { days, min_cooccurrence: minCooccurrence, max_nodes: maxNodes }
  });
}

// 获取异常事件
export function fetchAnomalies(days: number = 7): Promise<ApiResponse<AnomalyResponse>> {
  return request.get('/mining/anomalies', { params: { days } });
}

// 根据关键词获取相关文章
export function fetchArticlesByKeyword(
  keyword: string,
  days: number = 7,
  limit: number = 20
): Promise<ApiResponse<RelatedArticle[]>> {
  return request.get('/mining/articles-by-keyword', {
    params: { keyword, days, limit }
  });
}

// 触发指数更新
export function updateIndices(days: number = 7): Promise<ApiResponse<{ updated_days: number }>> {
  return request.post('/mining/update-indices', null, { params: { days } });
}

// 作者关系网络
export interface AuthorNetworkData {
  nodes: Array<{
    id: string;
    name: string;
    value: number;
    symbolSize: number;
  }>;
  edges: Array<{
    source: string;
    target: string;
    value: number;
    common_keywords: string[];
  }>;
  total_authors: number;
  connections: number;
}

export function fetchAuthorNetwork(days: number = 30, minArticles: number = 2): Promise<ApiResponse<AuthorNetworkData>> {
  return request.get('/mining/author-network', { params: { days, min_articles: minArticles } });
}

// 阅读模式分析
export interface ReadingPatternItem {
  range: string;
  count: number;
  avg_views: number;
  avg_read_time?: number;
  avg_sentiment?: number;
}

export interface ReadingPatternsResponse {
  word_length_analysis: ReadingPatternItem[];
  read_time_analysis: ReadingPatternItem[];
}

export function fetchReadingPatterns(days: number = 30): Promise<ApiResponse<ReadingPatternsResponse>> {
  return request.get('/mining/reading-patterns', { params: { days } });
}

// 地域情感分析
export interface GeoSentimentItem {
  location: string;
  article_count: number;
  avg_sentiment: number;
  positive: number;
  negative: number;
  neutral: number;
  sentiment_distribution: {
    positive: number;
    negative: number;
    neutral: number;
  };
}

export function fetchGeoSentiment(days: number = 30): Promise<ApiResponse<GeoSentimentItem[]>> {
  return request.get('/mining/geo-sentiment', { params: { days } });
}
