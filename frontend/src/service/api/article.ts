import request from '../request';
import type { ApiResponse, Article, ArticleQuery, ArticleListResponse } from '@/typings/api';

export function fetchArticles(params?: ArticleQuery): Promise<ApiResponse<ArticleListResponse>> {
  return request.get('/articles', { params });
}

export function fetchArticle(id: number): Promise<ApiResponse<Article>> {
  return request.get(`/articles/${id}`);
}

export function deleteArticle(id: number): Promise<ApiResponse<void>> {
  return request.delete(`/articles/${id}`);
}
