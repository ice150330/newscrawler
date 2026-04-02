import request from '../request';
import type { ApiResponse } from '@/typings/api';

export function runAnalysis(force: boolean = false): Promise<ApiResponse<{ task_id: string; pending_count: number }>> {
  return request.post('/analysis/run', { force });
}

export function getAnalysisStatus(taskId: string): Promise<ApiResponse<{
  task_id: string;
  status: string;
  progress: number;
  message: string;
  meta: Record<string, unknown>;
}>> {
  return request.get(`/analysis/status/${taskId}`);
}

export function getPendingCount(): Promise<ApiResponse<{
  pending_count: number;
  total_count: number;
  analyzed_count: number;
}>> {
  return request.get('/analysis/pending');
}

export function getSystemStatus(): Promise<ApiResponse<{
  timestamp: string;
  overall: string;
  services: {
    database: { status: string; message: string };
    redis: { status: string; message: string };
    celery: { status: string; message: string; workers?: string[] };
  };
}>> {
  return request.get('/system/status');
}

export function getSystemInfo(): Promise<ApiResponse<{
  version: string;
  database_type: string;
  statistics: {
    total_articles: number;
    analyzed_articles: number;
    pending_articles: number;
  };
  config: {
    enabled_sources: string[];
  };
}>> {
  return request.get('/system/info');
}