<template>
  <div class="space-y-6">
    <!-- 统计卡片 -->
    <div v-if="statsStore.loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <n-skeleton v-for="i in 4" :key="i" height="80px" />
    </div>
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <stat-card title="今日采集" :value="statsStore.stats.todayCount" :change="5.2" change-type="up" icon="ep:collection" color="bg-gradient-blue" />
      <stat-card title="文章总数" :value="statsStore.stats.totalArticles" :change="3.1" change-type="up" icon="ep:document" color="bg-gradient-green" />
      <stat-card title="数据源" :value="statsStore.stats.sources" :change="-1.5" change-type="down" icon="ep:data-analysis" color="bg-gradient-purple" />
      <stat-card title="活跃用户" value="0" :change="8.7" change-type="up" icon="ep:user" color="bg-gradient-orange" />
    </div>

    <!-- 图表区域 -->
    <n-grid :x-gap="16" :y-gap="16" responsive="screen">
      <n-grid-item span="24 l:14">
        <n-card title="7日采集趋势">
          <div ref="trendChartRef" class="h-72" />
        </n-card>
      </n-grid-item>
      <n-grid-item span="24 l:10">
        <n-card title="情感分布">
          <div ref="sentimentChartRef" class="h-72" />
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-grid :x-gap="16" :y-gap="16" responsive="screen">
      <n-grid-item span="24 l:14">
        <n-card title="热门关键词">
          <div ref="keywordChartRef" class="h-72" />
        </n-card>
      </n-grid-item>
      <n-grid-item span="24 l:10">
        <n-card title="数据源分布">
          <div ref="sourceChartRef" class="h-72" />
        </n-card>
      </n-grid-item>
    </n-grid>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import * as echarts from 'echarts';
import { useStatsStore } from '@/stores';
import { useChart } from '@/composables/useChart';
import StatCard from './components/stat-card.vue';
import type { TimeSeriesData, Keyword } from '@/typings/api';

const statsStore = useStatsStore();

const trendChartRef = ref<HTMLDivElement | null>(null);
const sentimentChartRef = ref<HTMLDivElement | null>(null);
const sourceChartRef = ref<HTMLDivElement | null>(null);
const keywordChartRef = ref<HTMLDivElement | null>(null);

const { initChart: initTrendChartInstance } = useChart(trendChartRef);
const { initChart: initSentimentChartInstance } = useChart(sentimentChartRef);
const { initChart: initKeywordChartInstance } = useChart(keywordChartRef);
const { initChart: initSourceChartInstance } = useChart(sourceChartRef);

const trendData = ref<TimeSeriesData[]>([]);

// 初始化趋势图
function initTrendChart() {
  if (!trendChartRef.value || trendData.value.length === 0) return;
  const dates = trendData.value.map(d => d.date);
  const values = trendData.value.map(d => d.count);
  initTrendChartInstance({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value' },
    series: [{
      data: values,
      type: 'line',
      smooth: true,
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
          { offset: 1, color: 'rgba(24, 144, 255, 0.05)' }
        ])
      },
      itemStyle: { color: '#1890ff' }
    }]
  });
}

// 情感分布图
function initSentimentChart() {
  if (!sentimentChartRef.value) return;
  const data = statsStore.stats.sentiment;
  initSentimentChartInstance({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { value: data.positive || 0, name: '正面', itemStyle: { color: '#52c41a' } },
        { value: data.neutral || 0, name: '中性', itemStyle: { color: '#1890ff' } },
        { value: data.negative || 0, name: '负面', itemStyle: { color: '#f5222d' } }
      ]
    }]
  });
}

// 关键词云图
function initKeywordChart() {
  if (!keywordChartRef.value) return;
  const data = statsStore.hotKeywords.slice(0, 20).map((k: Keyword, i: number) => ({
    name: k.word,
    value: [i % 10, Math.floor(i / 10), Math.round(k.weight * 1000)],
    symbolSize: Math.sqrt(k.weight * 1000) * 3,
    itemStyle: { color: `hsl(${Math.random() * 360}, 70%, 50%)` }
  }));
  initKeywordChartInstance({
    tooltip: {},
    xAxis: { show: false, min: 0, max: 9 },
    yAxis: { show: false, min: 0, max: 2 },
    series: [{
      type: 'scatter',
      symbolSize: (d: number[]) => d[2] / 10,
      data: data,
      label: { show: true, formatter: (p: { dataIndex: number }) => statsStore.hotKeywords[p.dataIndex]?.word || '' }
    }]
  });
}

// 数据源分布
function initSourceChart() {
  if (!sourceChartRef.value) return;
  const data = statsStore.sourceDistribution;
  initSourceChartInstance({
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: { type: 'category', data: Object.keys(data), axisLabel: { rotate: 30 } },
    yAxis: { type: 'value' },
    series: [{
      data: Object.values(data),
      type: 'bar',
      itemStyle: { color: '#722ed1', borderRadius: [4, 4, 0, 0] }
    }]
  });
}

onMounted(async () => {
  await statsStore.fetchStats();
  await statsStore.fetchKeywords();
  await statsStore.fetchSources();
  trendData.value = await statsStore.fetchTrend(7);
  
  initTrendChart();
  initSentimentChart();
  initKeywordChart();
  initSourceChart();
});
</script>

<style scoped>
.bg-gradient-blue {
  background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
}
.bg-gradient-green {
  background: linear-gradient(135deg, #52c41a 0%, #389e0d 100%);
}
.bg-gradient-purple {
  background: linear-gradient(135deg, #722ed1 0%, #531dab 100%);
}
.bg-gradient-orange {
  background: linear-gradient(135deg, #fa8c16 0%, #d46b08 100%);
}
</style>
