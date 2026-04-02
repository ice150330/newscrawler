import { ref } from 'vue';
import { defineStore } from 'pinia';
import { fetchSpiders, startSpider, getSpiderStatus, updateSpiderConfig, stopSpiderTask } from '@/service/api/spider';
import { fetchStats } from '@/service/api/stats';
import type { Spider } from '@/typings/api';

export const useSpiderStore = defineStore('spider', () => {
  const spiders = ref<Spider[]>([]);
  const loading = ref(false);
  const runningMap = ref<Record<string, boolean>>({});
  const taskMap = ref<Record<string, string>>({});
  const todayArticles = ref(0);

  async function fetchSpiderList() {
    loading.value = true;
    try {
      const { data } = await fetchSpiders();
      if (data) spiders.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function startSpiderByName(name: string) {
    runningMap.value[name] = true;
    try {
      const { data } = await startSpider(name);
      if (data?.task_id) {
        taskMap.value[name] = data.task_id;
        await pollStatus(data.task_id, name);
      }
    } catch (error) {
      runningMap.value[name] = false;
      throw error;
    }
  }

  async function stopSpider(name: string) {
    const taskId = taskMap.value[name];
    if (taskId) {
      try {
        await stopSpiderTask(taskId, name);
        delete taskMap.value[name];
      } catch (error) {
        console.error('停止爬虫失败:', error);
      }
    }
    runningMap.value[name] = false;
  }

  async function pollStatus(taskId: string, spiderName: string) {
    const interval = setInterval(async () => {
      try {
        const { data } = await getSpiderStatus(taskId);
        if (data?.status === 'completed' || data?.status === 'failed') {
          clearInterval(interval);
          runningMap.value[spiderName] = false;
          delete taskMap.value[spiderName];
        }
      } catch {
        clearInterval(interval);
        runningMap.value[spiderName] = false;
      }
    }, 2000);
  }

  async function fetchSpiderStats() {
    try {
      const { data } = await fetchStats();
      if (data) {
        todayArticles.value = data.todayArticles || 0;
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
    fetchSpiders: fetchSpiderList,
    startSpider: startSpiderByName,
    stopSpider,
    fetchSpiderStats,
    updateConfig
  };
});
