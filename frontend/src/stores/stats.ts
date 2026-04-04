import { ref, computed } from 'vue';
import { defineStore } from 'pinia';
import { fetchStats, fetchTrend, fetchTopKeywords, fetchSourceDistribution, refreshStats } from '@/service/api';
import type { StatsData, Keyword, SentimentTrend } from '@/typings/api';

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
  const sentimentTrend = ref<SentimentTrend[]>([]);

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
    // 保存完整的情感趋势数据
    sentimentTrend.value = (res.data || []).map((item: any) => ({
      date: item.date,
      positive: item.positive || 0,
      negative: item.negative || 0,
      neutral: item.neutral || 0,
      avg_sentiment: item.avg_sentiment || 0
    }));
    // 返回总数量用于采集趋势图
    return sentimentTrend.value.map(item => ({
      date: item.date,
      count: item.positive + item.negative + item.neutral
    }));
  }

  // 获取情感分布数据（用于各图表统一）
  const sentimentDistribution = computed(() => {
    const s = stats.value.sentiment;
    return [
      { name: '正面', value: s.positive || 0, itemStyle: { color: '#52c41a' } },
      { name: '中性', value: s.neutral || 0, itemStyle: { color: '#faad14' } },
      { name: '负面', value: s.negative || 0, itemStyle: { color: '#f5222d' } }
    ];
  });

  // 刷新统计数据
  async function refreshStatsData(days: number = 7) {
    const res = await refreshStats(days);
    // 刷新后重新获取数据
    await fetchTrendData(days);
    await fetchStatsData();
    return res.data;
  }

  return {
    stats,
    loading,
    hotKeywords,
    sourceDistribution,
    sentimentTrend,
    sentimentDistribution,
    positiveRate,
    fetchStats: fetchStatsData,
    fetchKeywords,
    fetchSources,
    fetchTrend: fetchTrendData,
    refreshStats: refreshStatsData
  };
});
