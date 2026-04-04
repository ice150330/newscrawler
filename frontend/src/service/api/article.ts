import request from '../request';
import type { ApiResponse, Article, ArticleQuery, ArticleListResponse, Source } from '@/typings/api';

export function fetchArticles(params?: ArticleQuery): Promise<ApiResponse<ArticleListResponse>> {
  return request.get('/articles', { params });
}

export function fetchArticle(id: number): Promise<ApiResponse<Article>> {
  return request.get(`/articles/${id}`);
}

export function deleteArticle(id: number): Promise<ApiResponse<void>> {
  return request.delete(`/articles/${id}`);
}

// 获取新闻源列表（从爬虫接口获取）
export function fetchSources(): Promise<ApiResponse<Source[]>> {
  return request.get('/spiders').then(res => {
    // 将爬虫列表转换为新闻源格式
    if (res.data) {
      const sources = res.data.map((spider: any) => ({
        id: spider.name,
        name: spider.source_name || spider.name,
        description: spider.description || '',
        enabled: spider.enabled
      }));
      return { ...res, data: sources };
    }
    return res;
  });
}
