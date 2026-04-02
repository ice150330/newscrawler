import { ref } from 'vue';
import { defineStore } from 'pinia';
import { runAnalysis, getAnalysisStatus, getPendingCount } from '@/service/api/analysis';

export const useAnalysisStore = defineStore('analysis', () => {
  const running = ref(false);
  const currentTaskId = ref<string | null>(null);
  const taskStatus = ref<'pending' | 'running' | 'completed' | 'failed' | null>(null);
  const taskProgress = ref(0);
  const taskMessage = ref('');
  const pendingCount = ref(0);
  const totalCount = ref(0);
  const analyzedCount = ref(0);

  async function startAnalysis(force: boolean = false) {
    running.value = true;
    taskProgress.value = 0;
    taskMessage.value = '正在启动分析任务...';
    taskStatus.value = 'running';
    
    try {
      const { data } = await runAnalysis(force);
      
      if (data?.task_id) {
        currentTaskId.value = data.task_id;
        taskMessage.value = `分析任务已启动，待处理 ${data.pending_count} 篇文章`;
        
        // 开始轮询状态
        await pollTaskStatus(data.task_id);
      } else {
        taskMessage.value = data?.message || '没有需要分析的文章';
        taskStatus.value = 'completed';
      }
    } catch (error: unknown) {
      const err = error as { message?: string };
      taskStatus.value = 'failed';
      taskMessage.value = err.message || '启动分析任务失败';
    } finally {
      running.value = false;
    }
  }

  async function pollTaskStatus(taskId: string) {
    const interval = setInterval(async () => {
      try {
        const { data } = await getAnalysisStatus(taskId);
        
        if (data) {
          taskStatus.value = data.status as typeof taskStatus.value;
          taskProgress.value = data.progress;
          taskMessage.value = data.message;
          
          if (data.status === 'completed' || data.status === 'failed') {
            clearInterval(interval);
            currentTaskId.value = null;
            
            // 刷新待处理数量
            await fetchPendingCount();
          }
        }
      } catch {
        clearInterval(interval);
        taskStatus.value = 'failed';
        taskMessage.value = '获取任务状态失败';
      }
    }, 2000);
  }

  async function fetchPendingCount() {
    try {
      const { data } = await getPendingCount();
      if (data) {
        pendingCount.value = data.pending_count;
        totalCount.value = data.total_count;
        analyzedCount.value = data.analyzed_count;
      }
    } catch {
      // 静默失败
    }
  }

  return {
    running,
    currentTaskId,
    taskStatus,
    taskProgress,
    taskMessage,
    pendingCount,
    totalCount,
    analyzedCount,
    startAnalysis,
    fetchPendingCount
  };
});