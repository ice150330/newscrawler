import { ref, computed } from 'vue';
import { defineStore } from 'pinia';
import { fetchStats, fetchTrend, fetchTopKeywords, fetchSourceDistribution } from '@/service/api';
import type { StatsData, Keyword } from '@/typings/api';

export const useStatsStore = defineStore('stats', () => {
  // 使用与后端一致的字段名
  const stats = ref<StatsData>({
    today_articles: 0,
    total_articles: 0,
    sources: {},
    sentiment: { positive: 0, neutral: 0, negative: 0 }
  });
  const loading = ref(false);
  const hotKeywords = ref<Keyword[]>([]);
  const sourceDistribution = ref<Record<string, number>>({});

  const positiveRate = computed(() => {
    const s = stats.value.sentiment;
    const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0);
    if (total === 0) return 0;
    return Math.round((s.positive || 0) / total * 100);
  });

  async function fetchStatsData() {
    loading.value = true;
    try {
      const res = await fetchStats();
      if (res.data) {
        // 直接使用后端返回的数据格式
        stats.value = {
          today_articles: res.data.today_articles || 0,
          total_articles: res.data.total_articles || 0,
          sources: res.data.sources || {},
          sentiment: res.data.sentiment || { positive: 0, neutral: 0, negative: 0 }
        };
      }
    } finally {
      loading.value = false;
    }
  }

  async function fetchKeywords(limit = 20) {
    const res = await fetchTopKeywords(limit);
    if (res.data) {
      hotKeywords.value = res.data.map((k: any) => ({
        word: k.word,
        weight: k.weight || k.count || 1,
        count: k.count
      }));
    }
  }

  async function fetchSources() {
    const res = await fetchSourceDistribution();
    if (res.data) {
      sourceDistribution.value = res.data;
    }
  }

  async function fetchTrendData(days = 7) {
    const res = await fetchTrend(days);
    // 转换后端数据格式为前端需要的格式
    return (res.data || []).map((item: any) => ({
      date: item.date,
      count: (item.positive || 0) + (item.negative || 0) + (item.neutral || 0)
    }));
  }

  return {
    stats,
    loading,
    hotKeywords,
    sourceDistribution,
    positiveRate,
    fetchStats: fetchStatsData,
    fetchKeywords,
    fetchSources,
    fetchTrend: fetchTrendData
  };
});
