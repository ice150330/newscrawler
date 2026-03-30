<template>
  <n-card title="舆情分析">
    <n-empty v-if="!hasData" description="暂无数据，请先启动爬虫采集数据" class="py-12" />
    
    <template v-else>
      <n-grid :x-gap="16" :cols="3" responsive="screen">
        <n-grid-item span="3 s:1">
          <div class="text-center p-6 bg-gray-50 rounded-lg">
            <div class="text-gray-500 mb-2">平均情感得分</div>
            <div :class="['text-4xl font-bold', avgScoreClass]">{{ avgScore.toFixed(2) }}</div>
          </div>
        </n-grid-item>
        <n-grid-item span="3 s:1">
          <div class="text-center p-6 bg-gray-50 rounded-lg">
            <div class="text-gray-500 mb-2">舆情热度</div>
            <div class="text-4xl font-bold text-blue-600">{{ heatLevel }}</div>
          </div>
        </n-grid-item>
        <n-grid-item span="3 s:1">
          <div class="text-center p-6 bg-gray-50 rounded-lg">
            <div class="text-gray-500 mb-2">主要情感倾向</div>
            <div :class="['text-4xl font-bold', dominantClass]">{{ dominantSentiment }}</div>
          </div>
        </n-grid-item>
      </n-grid>

      <n-divider />

      <h4 class="font-medium mb-4">分析报告</h4>
      <div class="text-gray-700 leading-relaxed">
        <p>基于最近的数据分析：</p>
        <ul class="list-disc list-inside mt-2 space-y-1">
          <li>共采集文章 {{ statsStore.stats.totalArticles }} 篇</li>
          <li>正面文章占比 {{ statsStore.positiveRate }}%</li>
          <li>热门关键词包括：{{ hotKeywordsText }}</li>
        </ul>
      </div>
    </template>
  </n-card>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { useStatsStore } from '@/stores';

const statsStore = useStatsStore();

const hasData = computed(() => statsStore.stats.totalArticles > 0);

const avgScore = computed(() => {
  const sentiment = statsStore.stats.sentiment;
  const total = (sentiment.positive || 0) + (sentiment.neutral || 0) + (sentiment.negative || 0);
  if (total === 0) return 0.5;
  return (sentiment.positive || 0) / total;
});

const avgScoreClass = computed(() => {
  if (avgScore.value > 0.6) return 'text-green-600';
  if (avgScore.value < 0.4) return 'text-red-600';
  return 'text-gray-600';
});

const heatLevel = computed(() => {
  const count = statsStore.stats.totalArticles;
  if (count > 1000) return '🔥🔥🔥 极高';
  if (count > 500) return '🔥🔥 高';
  if (count > 100) return '🔥 中等';
  return '📊 较低';
});

const dominantSentiment = computed(() => {
  const sentiment = statsStore.stats.sentiment;
  const pos = sentiment.positive || 0;
  const neg = sentiment.negative || 0;
  const neu = sentiment.neutral || 0;
  if (pos >= neg && pos >= neu) return '正面';
  if (neg >= pos && neg >= neu) return '负面';
  return '中性';
});

const dominantClass = computed(() => {
  const map: Record<string, string> = { '正面': 'text-green-600', '负面': 'text-red-600', '中性': 'text-gray-600' };
  return map[dominantSentiment.value] || '';
});

const hotKeywordsText = computed(() => {
  return statsStore.hotKeywords.slice(0, 5).map(k => k.word).join('、') || '暂无数据';
});

onMounted(() => {
  statsStore.fetchStats();
  statsStore.fetchKeywords();
});
</script>
