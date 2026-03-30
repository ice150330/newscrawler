import request from '../request';
import type { ApiResponse, Spider } from '@/typings/api';

export function fetchSpiders(): Promise<ApiResponse<Spider[]>> {
  return request.get('/spiders');
}

export function startSpider(name: string): Promise<ApiResponse<{ task_id: string }>> {
  return request.post(`/spiders/${name}/start`);
}

export function getSpiderStatus(taskId: string): Promise<ApiResponse<{ status: string; progress: number }>> {
  return request.get(`/spiders/tasks/${taskId}`);
}
