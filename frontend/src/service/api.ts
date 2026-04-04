import request from './request';
import type {
  ApiResponse,
  Article,
  ArticleDetail,
  ArticleQuery,
  ArticleListResponse,
  StatsData,
  Spider,
  Topic,
  Source
} from '@/typings/api';

// 文章相关
export function fetchArticles(params?: ArticleQuery): Promise<ApiResponse<ArticleListResponse>> {
  return request.get('/articles', { params });
}

export function fetchArticle(id: number): Promise<ApiResponse<ArticleDetail>> {
  return request.get(`/articles/${id}`);
}

export function fetchRelatedArticles(articleId: number): Promise<ApiResponse<Article[]>> {
  return request.get(`/articles/${articleId}/related`);
}

export function deleteArticle(id: number): Promise<ApiResponse<void>> {
  return request.delete(`/articles/${id}`);
}

// 新闻源相关
export function fetchSources(): Promise<ApiResponse<Source[]>> {
  return fetchStats().then(res => {
    const sources = res.data?.sources || {};
    const sourceList = Object.keys(sources).map(name => ({
      id: name,
      name: name,
      enabled: true
    }));
    return {
      ...res,
      data: sourceList
    };
  });
}

// 统计相关
export function fetchStats(): Promise<ApiResponse<StatsData>> {
  return request.get('/stats');
}

// 刷新统计数据
export function refreshStats(days: number = 7): Promise<ApiResponse<{ updated: number; records: any[] }>> {
  return request.post(`/stats/refresh?days=${days}`);
}

// 情感趋势（后端路由为 /sentiment/trend）
export function fetchTrend(days: number = 7): Promise<ApiResponse<Array<{ date: string; positive: number; negative: number; neutral: number; avg_sentiment: number }>>> {
  return request.get('/sentiment/trend', { params: { days } });
}

// 热门关键词（后端路由为 /keywords/hot）
export function fetchTopKeywords(_limit: number = 20, days: number = 7): Promise<ApiResponse<Array<{ word: string; weight: number; count?: number }>>> {
  return request.get('/keywords/hot', { params: { days } });
}

// 爬虫相关
export function fetchSpiders(): Promise<ApiResponse<Spider[]>> {
  return request.get('/spiders');
}

export function startSpider(name: string): Promise<ApiResponse<{ task_id: string }>> {
  return request.post('/spiders/run', { spider: name });
}

// 以下API后端暂未实现，预留接口
export function getSpiderStatus(_taskId: string): Promise<ApiResponse<{ status: string; progress: number }>> {
  return Promise.resolve({ data: { status: 'running', progress: 50 }, success: true, message: 'success' });
}

export function fetchSentimentDistribution(): Promise<ApiResponse<{ positive: number; neutral: number; negative: number }>> {
  return fetchStats().then(res => ({
    ...res,
    data: res.data?.sentiment || { positive: 0, neutral: 0, negative: 0 }
  }));
}

export function fetchSourceDistribution(): Promise<ApiResponse<Record<string, number>>> {
  return fetchStats().then(res => ({
    ...res,
    data: res.data?.sources || {}
  }));
}

// 话题相关（预留）
export function fetchTopics(): Promise<ApiResponse<Topic[]>> {
  return Promise.resolve({ data: [], success: true, message: 'success' });
}

export function fetchTopic(_id: number): Promise<ApiResponse<Topic>> {
  return Promise.resolve({ data: null as unknown as Topic, success: true, message: 'success' });
}

export function extractTopics(_params: { hours?: number; min_articles?: number }): Promise<ApiResponse<Topic[]>> {
  return Promise.resolve({ data: [], success: true, message: 'success' });
}
