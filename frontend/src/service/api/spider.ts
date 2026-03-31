import request from '../request';
import type { ApiResponse, Spider } from '@/typings/api';

export function fetchSpiders(): Promise<ApiResponse<Spider[]>> {
  return request.get('/spiders');
}

export function startSpider(name: string): Promise<ApiResponse<{ task_id: string }>> {
  return request.post('/spiders/run', { spider: name });
}

export function getSpiderStatus(taskId: string): Promise<ApiResponse<{ status: string; progress: number }>> {
  return request.get(`/spiders/tasks/${taskId}`);
}

export function updateSpiderConfig(
  name: string,
  config: { enabled?: boolean; update_interval?: number }
): Promise<ApiResponse<void>> {
  return request.put(`/spiders/${name}/config`, config);
}
