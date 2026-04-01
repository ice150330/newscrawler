import { ref } from 'vue';
import { defineStore } from 'pinia';
import { fetchSpiders, startSpider, getSpiderStatus, updateSpiderConfig } from '@/service/api/spider';
import { fetchStats } from '@/service/api/stats';
import type { Spider } from '@/typings/api';

export const useSpiderStore = defineStore('spider', () => {
  const spiders = ref<Spider[]>([]);
  const loading = ref(false);
  const runningMap = ref<Record<string, boolean>>({});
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
      // 可以添加轮询逻辑来更新状态
      if (data?.task_id) {
        await pollStatus(data.task_id, name);
      }
    } finally {
      runningMap.value[name] = false;
    }
  }

  async function pollStatus(taskId: string, spiderName: string) {
    const interval = setInterval(async () => {
      try {
        const { data } = await getSpiderStatus(taskId);
        if (data?.status === 'completed' || data?.status === 'failed') {
          clearInterval(interval);
          runningMap.value[spiderName] = false;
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
      // 更新本地数据
      const spider = spiders.value.find(s => s.name === name);
      if (spider) {
        if (config.enabled !== undefined) {
          spider.enabled = config.enabled;
        }
      }
    }
    return res;
  }

  return {
    spiders,
    loading,
    runningMap,
    todayArticles,
    fetchSpiders: fetchSpiderList,
    startSpider: startSpiderByName,
    fetchSpiderStats,
    updateConfig
  };
});
