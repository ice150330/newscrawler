import request from '../request';
import type { ApiResponse, Spider } from '@/typings/api';

export interface SpiderLogEntry {
  time: string;
  level: string;
  message: string;
  type: 'info' | 'success' | 'error' | 'warning';
}

export interface SpiderStatus {
  task_id: string;
  status: string;
  progress: number;
  message: string;
  scraped: number;
  errors: number;
  eta?: string;
  speed?: number;
  elapsed?: number;
  target_count?: number;
  start_time?: string;
  end_time?: string;
}

export interface SpiderLogsResponse {
  task_id: string;
  logs: SpiderLogEntry[];
  total: number;
  has_more: boolean;
}

export function fetchSpiders(): Promise<ApiResponse<Spider[]>> {
  return request.get('/spiders');
}

export function startSpider(
  name: string, 
  articleCount: number = 5,
  delay: number = 1
): Promise<ApiResponse<{ task_id: string }>> {
  return request.post('/spiders/run', { 
    spider: name, 
    article_count: articleCount,
    delay: delay 
  });
}

export function getSpiderStatus(taskId: string): Promise<ApiResponse<SpiderStatus>> {
  return request.get(`/spiders/tasks/${taskId}`);
}

export function getSpiderLogs(
  taskId: string, 
  offset: number = 0, 
  limit: number = 100
): Promise<ApiResponse<SpiderLogsResponse>> {
  return request.get(`/spiders/tasks/${taskId}/logs`, {
    params: { offset, limit }
  });
}

export function stopSpiderTask(taskId: string): Promise<ApiResponse<void>> {
  return request.post(`/spiders/${taskId}/stop`);
}

export function updateSpiderConfig(
  name: string,
  config: { enabled?: boolean; update_interval?: number }
): Promise<ApiResponse<void>> {
  return request.put(`/spiders/${name}/config`, config);
}
