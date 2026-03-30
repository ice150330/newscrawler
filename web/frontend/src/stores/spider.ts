import { ref } from 'vue';
import { defineStore } from 'pinia';
import { fetchSpiders, startSpider, getSpiderStatus } from '@/service/api';
import type { Spider } from '@/typings/api';

export const useSpiderStore = defineStore('spider', () => {
  const spiders = ref<Spider[]>([]);
  const loading = ref(false);
  const runningMap = ref<Record<string, boolean>>({});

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

  return {
    spiders,
    loading,
    runningMap,
    fetchSpiders: fetchSpiderList,
    startSpider: startSpiderByName
  };
});
