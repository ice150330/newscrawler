import request from '../request';
import type { ApiResponse } from '@/typings/api';

// 地域分布
export interface GeoDistributionItem {
  location: string;
  count: number;
  avg_sentiment: number;
}

export interface GeoDistributionResponse {
  distribution: GeoDistributionItem[];
  total_locations: number;
}

// 作者统计
export interface AuthorStat {
  author: string;
  article_count: number;
  total_views: number;
  avg_word_count: number;
}

// 标签云
export interface TagCloudItem {
  name: string;
  value: number;
  weight: number;
}

// 分类时间线
export interface CategoryTimelineItem {
  date: string;
  count: number;
  sentiment: number;
}

export type CategoryTimelineResponse = Record<string, CategoryTimelineItem[]>;

// 内容统计
export interface ContentStats {
  avg_word_count: number;
  max_word_count: number;
  min_word_count: number;
  avg_read_time: number;
  avg_views: number;
  total_views: number;
  total_articles: number;
  word_distribution: {
    short: number;
    medium: number;
    long: number;
  };
}

// 热门作者
export interface HotAuthor {
  author: string;
  article_count: number;
  total_views: number;
  avg_sentiment: number;
  hot_score: number;
}

// 获取地域分布
export function fetchGeoDistribution(days: number = 30): Promise<ApiResponse<GeoDistributionResponse>> {
  return request.get('/analysis/geo-distribution', { params: { days } });
}

// 获取作者统计
export function fetchAuthorStats(limit: number = 20): Promise<ApiResponse<AuthorStat[]>> {
  return request.get('/analysis/author-stats', { params: { limit } });
}

// 获取标签云
export function fetchTagCloud(limit: number = 50): Promise<ApiResponse<TagCloudItem[]>> {
  return request.get('/analysis/tag-cloud', { params: { limit } });
}

// 获取分类时间线
export function fetchCategoryTimeline(days: number = 30): Promise<ApiResponse<CategoryTimelineResponse>> {
  return request.get('/analysis/category-timeline', { params: { days } });
}

// 获取内容统计
export function fetchContentStats(): Promise<ApiResponse<ContentStats>> {
  return request.get('/analysis/content-stats');
}

// 获取热门作者
export function fetchHotAuthors(days: number = 7, limit: number = 10): Promise<ApiResponse<HotAuthor[]>> {
  return request.get('/analysis/hot-authors', { params: { days, limit } });
}
