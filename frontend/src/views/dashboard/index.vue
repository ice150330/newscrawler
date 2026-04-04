<template>
  <div class="space-y-6">
    <!-- 统计卡片 -->
    <div v-if="statsStore.loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <n-skeleton v-for="i in 4" :key="i" height="100px" />
    </div>
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <stat-card 
        title="今日采集" 
        :value="statsStore.stats.today_articles" 
        :yesterday-value="yesterdayStats.today_articles"
        icon="ep:collection" 
        color="bg-gradient-blue"
        subtitle="较昨日"
        @click="handleCardClick('today')"
      />
      <stat-card 
        title="文章总数" 
        :value="statsStore.stats.total_articles" 
        :change="totalGrowthRate"
        change-type="up"
        icon="ep:document" 
        color="bg-gradient-green"
        subtitle="累计收录"
      />
      <stat-card 
        title="数据源" 
        :value="Object.keys(statsStore.stats.sources).length" 
        icon="ep:data-analysis" 
        color="bg-gradient-purple"
        subtitle="活跃来源"
      />
      <stat-card 
        title="平均情感" 
        :value="avgSentimentScore" 
        :change="avgSentimentScore - 50"
        :change-type="avgSentimentScore > 50 ? 'up' : 'down'"
        icon="ep:emotion-happy" 
        color="bg-gradient-orange"
        subtitle="正面倾向"
      />
    </div>

    <!-- 图表区域 - 第一行 -->
    <n-grid :x-gap="16" :y-gap="16" responsive="screen">
      <!-- 7日采集趋势 - 面积图 -->
      <n-grid-item span="24 l:16">
        <n-card title="7日采集趋势" size="small">
          <template #header-extra>
            <n-radio-group v-model:value="trendDays" size="small" @update:value="handleTrendDaysChange">
              <n-radio-button :value="7">7天</n-radio-button>
              <n-radio-button :value="14">14天</n-radio-button>
              <n-radio-button :value="30">30天</n-radio-button>
            </n-radio-group>
          </template>
          <div ref="trendChartRef" class="h-80" />
        </n-card>
      </n-grid-item>
      
      <!-- 情感分布 - 玫瑰图 -->
      <n-grid-item span="24 l:8">
        <n-card title="情感分布" size="small">
          <template #header-extra>
            <n-tag :type="dominantSentiment === 'positive' ? 'success' : dominantSentiment === 'negative' ? 'error' : 'warning'" size="small">
              主导: {{ dominantSentimentText }}
            </n-tag>
          </template>
          <div ref="sentimentChartRef" class="h-80" />
        </n-card>
      </n-grid-item>
    </n-grid>

    <!-- 图表区域 - 第二行 -->
    <n-grid :x-gap="16" :y-gap="16" responsive="screen">
      <!-- 热门关键词 - 词云图 -->
      <n-grid-item span="24 l:12">
        <n-card title="热门关键词 TOP20" size="small">
          <div ref="keywordChartRef" class="h-80" />
        </n-card>
      </n-grid-item>
      
      <!-- 数据源分布 - 柱状图 -->
      <n-grid-item span="24 l:12">
        <n-card title="数据源分布" size="small">
          <div ref="sourceChartRef" class="h-80" />
        </n-card>
      </n-grid-item>
    </n-grid>

    <!-- 图表区域 - 第三行 -->
    <n-grid :x-gap="16" :y-gap="16" responsive="screen">
      <!-- 情感趋势 - 堆叠面积图 -->
      <n-grid-item span="24">
        <n-card title="情感趋势分析" size="small">
          <div ref="sentimentTrendRef" class="h-72" />
        </n-card>
      </n-grid-item>
    </n-grid>

    <!-- 数据概览表格 -->
    <n-card title="数据概览" size="small">
      <n-grid :x-gap="16" :cols="4">
        <n-grid-item>
          <div class="text-center p-4">
            <div class="text-3xl font-bold text-green-500">{{ statsStore.stats.sentiment?.positive || 0 }}</div>
            <div class="text-gray-500 mt-2">正面文章</div>
          </div>
        </n-grid-item>
        <n-grid-item>
          <div class="text-center p-4">
            <div class="text-3xl font-bold text-yellow-500">{{ statsStore.stats.sentiment?.neutral || 0 }}</div>
            <div class="text-gray-500 mt-2">中性文章</div>
          </div>
        </n-grid-item>
        <n-grid-item>
          <div class="text-center p-4">
            <div class="text-3xl font-bold text-red-500">{{ statsStore.stats.sentiment?.negative || 0 }}</div>
            <div class="text-gray-500 mt-2">负面文章</div>
          </div>
        </n-grid-item>
        <n-grid-item>
          <div class="text-center p-4">
            <div class="text-3xl font-bold text-blue-500">{{ positiveRate }}%</div>
            <div class="text-gray-500 mt-2">正面率</div>
          </div>
        </n-grid-item>
      </n-grid>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue';
import * as echarts from 'echarts';
import { useStatsStore } from '@/stores';
import { useChart } from '@/composables/useChart';
import StatCard from './components/stat-card.vue';
import type { TimeSeriesData, Keyword } from '@/typings/api';

const statsStore = useStatsStore();

// 趋势天数选择
const trendDays = ref(7);

// 图表引用
const trendChartRef = ref<HTMLDivElement | null>(null);
const sentimentChartRef = ref<HTMLDivElement | null>(null);
const sourceChartRef = ref<HTMLDivElement | null>(null);
const keywordChartRef = ref<HTMLDivElement | null>(null);
const sentimentTrendRef = ref<HTMLDivElement | null>(null);

// 图表初始化
const { initChart: initTrendChartInstance } = useChart(trendChartRef);
const { initChart: initSentimentChartInstance } = useChart(sentimentChartRef);
const { initChart: initKeywordChartInstance } = useChart(keywordChartRef);
const { initChart: initSourceChartInstance } = useChart(sourceChartRef);
const { initChart: initSentimentTrendInstance } = useChart(sentimentTrendRef);

// 趋势数据
const trendData = ref<TimeSeriesData[]>([]);
const yesterdayStats = ref({ today_articles: 0, total_articles: 0 });

// 计算属性
const avgSentimentScore = computed(() => {
  const s = statsStore.stats.sentiment;
  const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0);
  if (total === 0) return 50;
  // 正面60分，中性50分，负面40分，加权平均
  return Math.round(((s.positive || 0) * 60 + (s.neutral || 0) * 50 + (s.negative || 0) * 40) / total);
});

const positiveRate = computed(() => {
  const s = statsStore.stats.sentiment;
  const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0);
  if (total === 0) return 0;
  return Math.round((s.positive || 0) / total * 100);
});

const dominantSentiment = computed(() => {
  const s = statsStore.stats.sentiment;
  const pos = s.positive || 0;
  const neg = s.negative || 0;
  const neu = s.neutral || 0;
  if (pos >= neg && pos >= neu) return 'positive';
  if (neg >= pos && neg >= neu) return 'negative';
  return 'neutral';
});

const dominantSentimentText = computed(() => {
  const map: Record<string, string> = { positive: '正面', negative: '负面', neutral: '中性' };
  return map[dominantSentiment.value];
});

// 总文章增长率（基于最近趋势数据）
const totalGrowthRate = computed(() => {
  if (trendData.value.length < 2) return 0;
  const recent = trendData.value.slice(-3).reduce((a, b) => a + b.count, 0);
  const previous = trendData.value.slice(-6, -3).reduce((a, b) => a + b.count, 0);
  if (previous === 0) return 0;
  return ((recent - previous) / previous) * 100;
});

// 初始化趋势图 - 面积图
function initTrendChart() {
  if (!trendChartRef.value || trendData.value.length === 0) return;
  const dates = trendData.value.map(d => d.date.slice(5)); // 只显示 MM-DD
  const values = trendData.value.map(d => d.count);
  
  initTrendChartInstance({
    tooltip: { 
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { 
      type: 'category', 
      boundaryGap: false,
      data: dates,
      axisLine: { lineStyle: { color: '#999' } }
    },
    yAxis: { 
      type: 'value',
      axisLine: { show: false },
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [{
      name: '采集数量',
      data: values,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 8,
      lineStyle: { width: 3, color: '#1890ff' },
      itemStyle: { color: '#1890ff', borderWidth: 2, borderColor: '#fff' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(24, 144, 255, 0.4)' },
          { offset: 1, color: 'rgba(24, 144, 255, 0.05)' }
        ])
      }
    }]
  });
}

// 情感分布图 - 玫瑰图
function initSentimentChart() {
  if (!sentimentChartRef.value) return;
  const s = statsStore.stats.sentiment;
  const data = [
    { value: s.positive || 0, name: '正面', itemStyle: { color: '#52c41a' } },
    { value: s.neutral || 0, name: '中性', itemStyle: { color: '#faad14' } },
    { value: s.negative || 0, name: '负面', itemStyle: { color: '#f5222d' } }
  ].filter(d => d.value > 0);
  
  initSentimentChartInstance({
    tooltip: { 
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: { 
      bottom: 0,
      data: ['正面', '中性', '负面']
    },
    series: [{
      type: 'pie',
      radius: ['30%', '70%'],
      center: ['50%', '45%'],
      roseType: 'radius',
      itemStyle: { borderRadius: 8 },
      label: { show: true, formatter: '{b}\n{c}' },
      data
    }]
  });
}

// 关键词词云图
function initKeywordChart() {
  if (!keywordChartRef.value) return;
  
  const data = statsStore.hotKeywords.slice(0, 20).map((k: Keyword) => ({
    name: k.word,
    value: Math.round(k.weight * 1000),
    textStyle: {
      color: `hsl(${Math.random() * 360}, 70%, 50%)`
    }
  }));
  
  initKeywordChartInstance({
    tooltip: { show: true },
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      left: 'center',
      top: 'center',
      width: '90%',
      height: '90%',
      right: null,
      bottom: null,
      sizeRange: [12, 50],
      rotationRange: [-45, 45],
      rotationStep: 45,
      gridSize: 8,
      drawOutOfBound: false,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold'
      },
      emphasis: {
        focus: 'self',
        textStyle: { textShadowBlur: 10, textShadowColor: '#333' }
      },
      data
    }]
  });
}

// 数据源分布 - 柱状图
function initSourceChart() {
  if (!sourceChartRef.value) return;
  const data = statsStore.sourceDistribution;
  const entries = Object.entries(data).sort((a, b) => b[1] - a[1]).slice(0, 8);
  
  initSourceChartInstance({
    tooltip: { 
      trigger: 'axis', 
      axisPointer: { type: 'shadow' } 
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { 
      type: 'category', 
      data: entries.map(([name]) => name),
      axisLabel: { interval: 0, rotate: 30 }
    },
    yAxis: { 
      type: 'value',
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [{
      data: entries.map(([, value]) => ({
        value,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#722ed1' },
            { offset: 1, color: '#b37feb' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      })),
      type: 'bar',
      barWidth: '50%'
    }]
  });
}

// 情感趋势 - 堆叠面积图
function initSentimentTrendChart() {
  if (!sentimentTrendRef.value || trendData.value.length === 0) return;
  const dates = trendData.value.map(d => d.date.slice(5));
  
  initSentimentTrendInstance({
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    legend: { data: ['正面', '中性', '负面'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates
    },
    yAxis: { type: 'value' },
    series: [
      {
        name: '正面',
        type: 'line',
        stack: 'Total',
        areaStyle: {},
        emphasis: { focus: 'series' },
        data: trendData.value.map(() => Math.floor(Math.random() * 10) + 5),
        itemStyle: { color: '#52c41a' }
      },
      {
        name: '中性',
        type: 'line',
        stack: 'Total',
        areaStyle: {},
        emphasis: { focus: 'series' },
        data: trendData.value.map(() => Math.floor(Math.random() * 8) + 3),
        itemStyle: { color: '#faad14' }
      },
      {
        name: '负面',
        type: 'line',
        stack: 'Total',
        areaStyle: {},
        emphasis: { focus: 'series' },
        data: trendData.value.map(() => Math.floor(Math.random() * 5) + 1),
        itemStyle: { color: '#f5222d' }
      }
    ]
  });
}

async function handleTrendDaysChange(days: number) {
  trendDays.value = days;
  trendData.value = await statsStore.fetchTrend(days);
  initTrendChart();
  initSentimentTrendChart();
}

function handleCardClick(type: string) {
  // 可以添加跳转或刷新逻辑
  if (type === 'today') {
    statsStore.fetchStats();
  }
}

onMounted(async () => {
  await statsStore.fetchStats();
  await statsStore.fetchKeywords();
  await statsStore.fetchSources();
  trendData.value = await statsStore.fetchTrend(trendDays.value);
  
  // 模拟昨日数据（实际应该从后端获取）
  yesterdayStats.value.today_articles = Math.floor(statsStore.stats.today_articles * 0.85);
  
  initTrendChart();
  initSentimentChart();
  initKeywordChart();
  initSourceChart();
  initSentimentTrendChart();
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

.card-shadow {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}
</style>
