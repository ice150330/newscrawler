import request from '../request';
import type { ApiResponse, StatsData, Keyword, TimeSeriesData } from '@/typings/api';

export function fetchStats(): Promise<ApiResponse<StatsData>> {
  return request.get('/stats');
}

export function fetchTrend(days: number = 7): Promise<ApiResponse<TimeSeriesData[]>> {
  return request.get('/stats/trend', { params: { days } });
}

export function fetchTopKeywords(limit: number = 20): Promise<ApiResponse<Keyword[]>> {
  return request.get('/stats/keywords', { params: { limit } });
}

export function fetchSentimentDistribution(): Promise<ApiResponse<{ positive: number; neutral: number; negative: number }>> {
  return request.get('/stats/sentiment');
}

export function fetchSourceDistribution(): Promise<ApiResponse<Record<string, number>>> {
  return request.get('/stats/sources');
}
