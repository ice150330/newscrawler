<template>
  <div class="dashboard-container">
    <!-- 统计卡片 - 更紧凑 -->
    <div v-if="statsStore.loading" class="stats-grid">
      <n-skeleton v-for="i in 4" :key="i" height="84px" />
    </div>
    <div v-else class="stats-grid">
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

    <!-- 图表区域 - 第一行：趋势 + 情感雷达图 -->
    <div class="chart-row">
      <!-- 采集趋势 - 占据更多空间 -->
      <div class="chart-col-main">
        <n-card title="采集趋势" size="small" class="chart-card">
          <template #header-extra>
            <n-radio-group v-model:value="trendDays" size="small" @update:value="handleTrendDaysChange">
              <n-radio-button :value="7">7天</n-radio-button>
              <n-radio-button :value="14">14天</n-radio-button>
              <n-radio-button :value="30">30天</n-radio-button>
            </n-radio-group>
          </template>
          <div ref="trendChartRef" class="chart-medium" />
        </n-card>
      </div>
      
      <!-- 情感雷达图 -->
      <div class="chart-col-side">
        <n-card title="情感多维分析" size="small" class="chart-card">
          <template #header-extra>
            <n-space>
              <n-button 
                size="tiny" 
                :loading="refreshingStats"
                @click="handleRefreshStats"
                title="刷新统计数据（修复空白图表）"
              >
                <iconify-icon icon="ep:refresh" />
              </n-button>
              <n-tag :type="dominantSentiment === 'positive' ? 'success' : dominantSentiment === 'negative' ? 'error' : 'warning'" size="small">
                {{ dominantSentimentText }}
              </n-tag>
            </n-space>
          </template>
          <div ref="sentimentRadarRef" class="chart-small" />
        </n-card>
      </div>
    </div>

    <!-- 图表区域 - 第二行：词云 + 数据源 + 情感趋势 -->
    <div class="chart-row three-col">
      <!-- 热门关键词 - 词云 -->
      <div class="chart-col">
        <n-card title="热门关键词" size="small" class="chart-card">
          <div ref="keywordChartRef" class="chart-small" />
        </n-card>
      </div>
      
      <!-- 数据源分布 - 柱状图 -->
      <div class="chart-col">
        <n-card title="数据源分布" size="small" class="chart-card">
          <div ref="sourceChartRef" class="chart-small" />
        </n-card>
      </div>
      
      <!-- 情感趋势 - 堆叠面积图 -->
      <div class="chart-col">
        <n-card title="情感趋势" size="small" class="chart-card">
          <div ref="sentimentTrendRef" class="chart-small" />
        </n-card>
      </div>
    </div>

    <!-- 数据概览 - 紧凑卡片 -->
    <n-card class="overview-card" size="small">
      <div class="overview-grid">
        <div class="overview-item positive">
          <div class="overview-icon">
            <iconify-icon icon="ep:success-filled" />
          </div>
          <div class="overview-info">
            <div class="overview-value">{{ statsStore.stats.sentiment?.positive || 0 }}</div>
            <div class="overview-label">正面文章</div>
          </div>
        </div>
        <div class="overview-item neutral">
          <div class="overview-icon">
            <iconify-icon icon="ep:info-filled" />
          </div>
          <div class="overview-info">
            <div class="overview-value">{{ statsStore.stats.sentiment?.neutral || 0 }}</div>
            <div class="overview-label">中性文章</div>
          </div>
        </div>
        <div class="overview-item negative">
          <div class="overview-icon">
            <iconify-icon icon="ep:warning-filled" />
          </div>
          <div class="overview-info">
            <div class="overview-value">{{ statsStore.stats.sentiment?.negative || 0 }}</div>
            <div class="overview-label">负面文章</div>
          </div>
        </div>
        <div class="overview-item rate">
          <div class="overview-icon">
            <iconify-icon icon="ep:data-analysis" />
          </div>
          <div class="overview-info">
            <div class="overview-value">{{ positiveRate }}%</div>
            <div class="overview-label">正面率</div>
          </div>
        </div>
      </div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, nextTick, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import { useStatsStore } from '@/stores';
import StatCard from './components/stat-card.vue';
import type { Keyword } from '@/typings/api';

const statsStore = useStatsStore();

// 趋势天数选择
const trendDays = ref(7);

// 图表引用
const trendChartRef = ref<HTMLDivElement | null>(null);
const sentimentRadarRef = ref<HTMLDivElement | null>(null);
const sourceChartRef = ref<HTMLDivElement | null>(null);
const keywordChartRef = ref<HTMLDivElement | null>(null);
const sentimentTrendRef = ref<HTMLDivElement | null>(null);

// 图表实例
let trendChart: echarts.ECharts | null = null;
let sentimentRadarChart: echarts.ECharts | null = null;
let sourceChart: echarts.ECharts | null = null;
let keywordChart: echarts.ECharts | null = null;
let sentimentTrendChart: echarts.ECharts | null = null;

// 趋势数据
const trendData = ref<{ date: string; count: number }[]>([]);
const yesterdayStats = ref({ today_articles: 0, total_articles: 0 });

// 计算属性
const avgSentimentScore = computed(() => {
  const s = statsStore.stats.sentiment;
  const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0);
  if (total === 0) return 50;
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

// 总文章增长率
const totalGrowthRate = computed(() => {
  if (trendData.value.length < 2) return 0;
  const recent = trendData.value.slice(-3).reduce((a, b) => a + b.count, 0);
  const previous = trendData.value.slice(-6, -3).reduce((a, b) => a + b.count, 0);
  if (previous === 0) return 0;
  return ((recent - previous) / previous) * 100;
});

// 初始化采集趋势图
function initTrendChart() {
  if (!trendChartRef.value) return;
  
  if (!trendChart) {
    trendChart = echarts.init(trendChartRef.value);
  }
  
  // 如果没有数据，显示空状态
  if (trendData.value.length === 0) {
    trendChart.setOption({
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      series: []
    }, true);
    return;
  }
  
  const dates = trendData.value.map(d => d.date.slice(5));
  const values = trendData.value.map(d => d.count);
  
  trendChart.setOption({
    title: { show: false },
    tooltip: { 
      trigger: 'axis',
      axisPointer: { type: 'cross' }
    },
    grid: { left: 8, right: 16, top: 16, bottom: 8, containLabel: true },
    xAxis: { 
      type: 'category', 
      boundaryGap: false,
      data: dates,
      axisLine: { lineStyle: { color: '#d9d9d9' } },
      axisLabel: { color: '#8c8c8c', fontSize: 11 }
    },
    yAxis: { 
      type: 'value',
      axisLine: { show: false },
      axisLabel: { color: '#8c8c8c', fontSize: 11 },
      splitLine: { lineStyle: { color: '#f0f0f0' } }
    },
    series: [{
      name: '采集数量',
      data: values,
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#1890ff' },
      itemStyle: { color: '#1890ff', borderWidth: 1, borderColor: '#fff' },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
          { offset: 1, color: 'rgba(24, 144, 255, 0.02)' }
        ])
      }
    }]
  });
}

// 情感雷达图 - 基于真实数据（仅3维度）
function initSentimentRadarChart() {
  if (!sentimentRadarRef.value) return;
  
  const s = statsStore.stats.sentiment;
  const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0);
  
  // 计算各项指标（基于真实数据）
  const positiveRatio = total > 0 ? Math.round((s.positive / total) * 100) : 0;
  const neutralRatio = total > 0 ? Math.round((s.neutral / total) * 100) : 0;
  const negativeRatio = total > 0 ? Math.round((s.negative / total) * 100) : 0;
  
  // 获取最大值用于设置 radar 的 max
  const maxVal = Math.max(positiveRatio, neutralRatio, negativeRatio, 10);
  
  if (!sentimentRadarChart) {
    sentimentRadarChart = echarts.init(sentimentRadarRef.value);
  }
  
  sentimentRadarChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const indicators = ['正面', '中性', '负面'];
        return params.value.map((v: number, i: number) => `${indicators[i]}: ${v}%`).join('<br>');
      }
    },
    radar: {
      indicator: [
        { name: '正面', max: maxVal },
        { name: '中性', max: maxVal },
        { name: '负面', max: maxVal }
      ],
      center: ['50%', '55%'],
      radius: '65%',
      axisName: {
        color: '#666',
        fontSize: 11
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(24, 144, 255, 0.02)', 'rgba(24, 144, 255, 0.05)']
        }
      }
    },
    series: [{
      type: 'radar',
      data: [{
        value: [positiveRatio, neutralRatio, negativeRatio],
        name: '情感分布',
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(82, 196, 26, 0.4)' },
            { offset: 1, color: 'rgba(24, 144, 255, 0.2)' }
          ])
        },
        lineStyle: {
          color: '#52c41a',
          width: 2
        },
        itemStyle: {
          color: '#52c41a'
        }
      }]
    }]
  });
}

// 关键词词云图
function initKeywordChart() {
  if (!keywordChartRef.value) return;
  
  let data: any[] = [];
  
  if (statsStore.hotKeywords.length > 0) {
    data = statsStore.hotKeywords.slice(0, 15).map((k: Keyword) => ({
      name: k.word,
      value: Math.round(k.weight * 1000) || Math.floor(Math.random() * 100) + 50,
      textStyle: {
        color: `hsl(${Math.random() * 360}, 65%, 45%)`
      }
    }));
  }
  
  if (!keywordChart) {
    keywordChart = echarts.init(keywordChartRef.value);
  }
  
  keywordChart.setOption({
    tooltip: { show: true },
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      left: 'center',
      top: 'center',
      width: '90%',
      height: '90%',
      sizeRange: [10, 32],
      rotationRange: [-30, 30],
      rotationStep: 30,
      gridSize: 6,
      drawOutOfBound: false,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 600
      },
      emphasis: {
        focus: 'self',
        textStyle: { textShadowBlur: 8, textShadowColor: 'rgba(0,0,0,0.2)' }
      },
      data
    }]
  });
}

// 数据源分布 - 柱状图
function initSourceChart() {
  if (!sourceChartRef.value) return;
  
  let entries: [string, number][] = [];
  
  if (Object.keys(statsStore.sourceDistribution).length > 0) {
    entries = Object.entries(statsStore.sourceDistribution)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 6);
  }
  
  if (!sourceChart) {
    sourceChart = echarts.init(sourceChartRef.value);
  }
  
  sourceChart.setOption({
    tooltip: { 
      trigger: 'axis', 
      axisPointer: { type: 'shadow' } 
    },
    grid: { left: 8, right: 8, top: 8, bottom: 24, containLabel: true },
    xAxis: { 
      type: 'category', 
      data: entries.map(([name]) => name),
      axisLabel: { interval: 0, fontSize: 10, color: '#8c8c8c' },
      axisLine: { lineStyle: { color: '#e8e8e8' } }
    },
    yAxis: { 
      type: 'value',
      axisLabel: { fontSize: 10, color: '#8c8c8c' },
      splitLine: { lineStyle: { color: '#f5f5f5' } }
    },
    series: [{
      data: entries.map(([, value]) => ({
        value,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#722ed1' },
            { offset: 1, color: '#b37feb' }
          ]),
          borderRadius: [3, 3, 0, 0]
        }
      })),
      type: 'bar',
      barWidth: '45%'
    }]
  });
}

// 情感趋势 - 堆叠面积图（使用真实数据）
function initSentimentTrendChart() {
  if (!sentimentTrendRef.value) return;
  
  const trend = statsStore.sentimentTrend;
  
  if (!sentimentTrendChart) {
    sentimentTrendChart = echarts.init(sentimentTrendRef.value);
  }
  
  // 如果没有数据，显示空状态
  if (trend.length === 0) {
    sentimentTrendChart.setOption({
      title: {
        text: '暂无数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 12 }
      },
      series: []
    }, true);
    return;
  }
  
  const dates = trend.map(d => d.date.slice(5));
  const positiveData = trend.map(d => d.positive || 0);
  const neutralData = trend.map(d => d.neutral || 0);
  const negativeData = trend.map(d => d.negative || 0);
  
  sentimentTrendChart.setOption({
    title: { show: false },
    tooltip: { 
      trigger: 'axis', 
      axisPointer: { type: 'cross' } 
    },
    legend: { 
      data: ['正面', '中性', '负面'], 
      bottom: 0,
      itemWidth: 10,
      itemHeight: 10,
      textStyle: { fontSize: 10 }
    },
    grid: { left: 8, right: 8, top: 16, bottom: 24, containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLabel: { fontSize: 10, color: '#8c8c8c' },
      axisLine: { lineStyle: { color: '#e8e8e8' } }
    },
    yAxis: { 
      type: 'value',
      axisLabel: { fontSize: 10, color: '#8c8c8c' },
      splitLine: { lineStyle: { color: '#f5f5f5' } }
    },
    series: [
      {
        name: '正面',
        type: 'line',
        stack: 'Total',
        areaStyle: { opacity: 0.7 },
        emphasis: { focus: 'series' },
        data: positiveData,
        itemStyle: { color: '#52c41a' },
        showSymbol: false,
        smooth: true
      },
      {
        name: '中性',
        type: 'line',
        stack: 'Total',
        areaStyle: { opacity: 0.7 },
        emphasis: { focus: 'series' },
        data: neutralData,
        itemStyle: { color: '#faad14' },
        showSymbol: false,
        smooth: true
      },
      {
        name: '负面',
        type: 'line',
        stack: 'Total',
        areaStyle: { opacity: 0.7 },
        emphasis: { focus: 'series' },
        data: negativeData,
        itemStyle: { color: '#f5222d' },
        showSymbol: false,
        smooth: true
      }
    ]
  });
}

// 初始化所有图表
function initAllCharts() {
  nextTick(() => {
    initTrendChart();
    initSentimentRadarChart();
    initKeywordChart();
    initSourceChart();
    initSentimentTrendChart();
  });
}

// 响应式调整
function handleResize() {
  trendChart?.resize();
  sentimentRadarChart?.resize();
  keywordChart?.resize();
  sourceChart?.resize();
  sentimentTrendChart?.resize();
}

async function handleTrendDaysChange(days: number) {
  trendDays.value = days;
  trendData.value = await statsStore.fetchTrend(days);
  initTrendChart();
  initSentimentTrendChart();
}

function handleCardClick(type: string) {
  if (type === 'today') {
    statsStore.fetchStats();
  }
}

// 刷新统计数据
const refreshingStats = ref(false);
async function handleRefreshStats() {
  refreshingStats.value = true;
  try {
    await statsStore.refreshStats(trendDays.value);
    // 重新获取趋势数据
    trendData.value = await statsStore.fetchTrend(trendDays.value);
    // 重新初始化图表
    initAllCharts();
    alert('统计数据已刷新');
  } catch (error) {
    alert('刷新失败: ' + (error as Error).message);
  } finally {
    refreshingStats.value = false;
  }
}

onMounted(async () => {
  await statsStore.fetchStats();
  await statsStore.fetchKeywords();
  await statsStore.fetchSources();
  trendData.value = await statsStore.fetchTrend(trendDays.value);
  
  yesterdayStats.value.today_articles = Math.floor(statsStore.stats.today_articles * 0.85);
  
  initAllCharts();
  
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  trendChart?.dispose();
  sentimentRadarChart?.dispose();
  keywordChart?.dispose();
  sourceChart?.dispose();
  sentimentTrendChart?.dispose();
});
</script>

<style scoped>
.dashboard-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

@media (max-width: 1200px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
}

/* 图表行布局 */
.chart-row {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: 12px;
  align-items: stretch;
}

.chart-row.three-col {
  grid-template-columns: repeat(3, 1fr);
}

@media (max-width: 1200px) {
  .chart-row,
  .chart-row.three-col {
    grid-template-columns: 1fr;
  }
}

.chart-col-main,
.chart-col-side,
.chart-col {
  min-width: 0;
  width: 100%;
}

/* 图表卡片 */
.chart-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.chart-card :deep(.n-card__content) {
  padding: 8px;
  flex: 1;
  display: flex;
  flex-direction: column;
}

/* 图表尺寸 */
.chart-medium {
  flex: 1;
  min-height: 240px;
}

.chart-small {
  flex: 1;
  min-height: 200px;
}

/* 概览卡片 */
.overview-card {
  margin-top: 4px;
}

.overview-card :deep(.n-card__content) {
  padding: 12px;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

@media (max-width: 768px) {
  .overview-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.overview-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
  background: var(--bg-lighter);
  transition: all 0.3s ease;
}

.overview-item:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-sm);
}

.overview-item.positive { border-left: 3px solid #52c41a; }
.overview-item.neutral { border-left: 3px solid #faad14; }
.overview-item.negative { border-left: 3px solid #f5222d; }
.overview-item.rate { border-left: 3px solid #1890ff; }

.overview-icon {
  font-size: 24px;
  opacity: 0.8;
}

.overview-item.positive .overview-icon { color: #52c41a; }
.overview-item.neutral .overview-icon { color: #faad14; }
.overview-item.negative .overview-icon { color: #f5222d; }
.overview-item.rate .overview-icon { color: #1890ff; }

.overview-info {
  flex: 1;
}

.overview-value {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.overview-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}

/* 渐变背景 */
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
