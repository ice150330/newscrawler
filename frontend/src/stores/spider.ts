import { ref } from 'vue';
import { defineStore } from 'pinia';
import { fetchSpiders, startSpider, getSpiderStatus, updateSpiderConfig, stopSpiderTask } from '@/service/api/spider';
import { fetchStats } from '@/service/api/stats';
import type { Spider, TaskStatus } from '@/typings/api';

export const useSpiderStore = defineStore('spider', () => {
  const spiders = ref<Spider[]>([]);
  const loading = ref(false);
  const runningMap = ref<Record<string, boolean>>({});
  const taskMap = ref<Record<string, string>>({});
  const todayArticles = ref(0);
  const totalArticles = ref(0);

  async function fetchSpiderList() {
    loading.value = true;
    try {
      const { data } = await fetchSpiders();
      if (data) spiders.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function startSpiderByName(name: string, articleCount: number = 5) {
    runningMap.value[name] = true;
    try {
      const { data } = await startSpider(name, articleCount);
      if (data?.task_id) {
        taskMap.value[name] = data.task_id;
      }
      return { success: true, data };
    } catch (error) {
      runningMap.value[name] = false;
      return { success: false, message: String(error) };
    }
  }

  async function stopSpider(name: string) {
    const taskId = taskMap.value[name];
    if (taskId) {
      try {
        await stopSpiderTask(taskId);
        delete taskMap.value[name];
      } catch (error) {
        console.error('停止爬虫失败:', error);
      }
    }
    runningMap.value[name] = false;
  }

  async function getTaskStatus(taskId: string): Promise<{ data?: TaskStatus }> {
    try {
      const { data } = await getSpiderStatus(taskId);
      return { data };
    } catch (error) {
      console.error('获取任务状态失败:', error);
      return {};
    }
  }

  async function fetchSpiderStats() {
    try {
      const { data } = await fetchStats();
      if (data) {
        // 使用正确的字段名（与后端一致）
        todayArticles.value = data.today_articles || 0;
        totalArticles.value = data.total_articles || 0;
      }
    } catch {
      // 静默失败，保持当前值
    }
  }

  async function updateConfig(name: string, config: { enabled?: boolean; update_interval?: number }) {
    const res = await updateSpiderConfig(name, config);
    if (res.success !== false) {
      const spider = spiders.value.find(s => s.name === name);
      if (spider && config.enabled !== undefined) {
        spider.enabled = config.enabled;
      }
    }
    return res;
  }

  return {
    spiders,
    loading,
    runningMap,
    taskMap,
    todayArticles,
    totalArticles,
    fetchSpiders: fetchSpiderList,
    startSpider: startSpiderByName,
    stopSpider,
    getTaskStatus,
    fetchSpiderStats,
    updateConfig
  };
});
