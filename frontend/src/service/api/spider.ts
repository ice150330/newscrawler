import request from '../request';
import type { ApiResponse, Spider } from '@/typings/api';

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

export function getSpiderStatus(taskId: string): Promise<ApiResponse<{
  task_id: string;
  status: string;
  progress: number;
  message: string;
  meta: Record<string, unknown>;
}>> {
  return request.get(`/spiders/tasks/${taskId}`);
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
