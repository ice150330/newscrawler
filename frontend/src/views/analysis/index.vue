<template>
  <div class="analysis-container">
    <!-- 页面标题 -->
    <n-card size="small" class="header-card">
      <div class="flex-between">
        <div class="flex items-center gap-3">
          <span class="text-xl font-medium">📊 深度分析</span>
          <n-tag type="info" size="small">全维度数据洞察</n-tag>
        </div>
        <n-button size="small" :loading="loading" @click="refreshAll">
          <iconify-icon icon="ep:refresh" class="mr-1" />
          刷新数据
        </n-button>
      </div>
    </n-card>

    <!-- 内容统计卡片 -->
    <div class="stats-grid" v-if="contentStats">
      <n-card size="small" class="stat-card">
        <n-statistic label="总文章数" :value="contentStats.total_articles" />
      </n-card>
      <n-card size="small" class="stat-card">
        <n-statistic label="总阅读量" :value="formatNumber(contentStats.total_views)" />
      </n-card>
      <n-card size="small" class="stat-card">
        <n-statistic label="平均字数" :value="contentStats.avg_word_count" />
      </n-card>
      <n-card size="small" class="stat-card">
        <n-statistic label="平均阅读时间" :value="contentStats.avg_read_time + '分钟'" />
      </n-card>
    </div>

    <!-- 地域分布 + 作者排行 -->
    <div class="split-layout">
      <!-- 地域分布 -->
      <n-card title="🗺️ 地域分布" size="small" class="chart-card">
        <div ref="geoChartRef" class="chart"></div>
      </n-card>

      <!-- 热门作者 -->
      <n-card title="✍️ 热门作者" size="small" class="chart-card">
        <div ref="authorChartRef" class="chart"></div>
      </n-card>
    </div>

    <!-- 标签云 + 分类趋势 -->
    <div class="split-layout">
      <!-- 标签云 -->
      <n-card title="🏷️ 标签云" size="small" class="chart-card">
        <div ref="tagCloudRef" class="chart"></div>
      </n-card>

      <!-- 分类趋势 -->
      <n-card title="📈 分类趋势" size="small" class="chart-card">
        <div ref="categoryTrendRef" class="chart"></div>
      </n-card>
    </div>

    <!-- 字数分布 -->
    <n-card title="📝 文章字数分布" size="small" class="chart-card">
      <div ref="wordDistRef" class="chart-large"></div>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useMessage } from 'naive-ui';
import * as echarts from 'echarts';
import { Icon } from '@iconify/vue';
import {
  fetchGeoDistribution,
  fetchHotAuthors,
  fetchTagCloud,
  fetchCategoryTimeline,
  fetchContentStats,
  type GeoDistributionItem,
  type HotAuthor,
  type TagCloudItem,
  type ContentStats,
  type CategoryTimelineResponse
} from '@/service/api/enhanced_analysis';

const IconifyIcon = Icon;
const message = useMessage();

// 加载状态
const loading = ref(false);

// 图表引用
const geoChartRef = ref<HTMLDivElement | null>(null);
const authorChartRef = ref<HTMLDivElement | null>(null);
const tagCloudRef = ref<HTMLDivElement | null>(null);
const categoryTrendRef = ref<HTMLDivElement | null>(null);
const wordDistRef = ref<HTMLDivElement | null>(null);

// 图表实例
let geoChart: echarts.ECharts | null = null;
let authorChart: echarts.ECharts | null = null;
let tagCloudChart: echarts.ECharts | null = null;
let categoryTrendChart: echarts.ECharts | null = null;
let wordDistChart: echarts.ECharts | null = null;

// 数据
const contentStats = ref<ContentStats | null>(null);
const geoData = ref<GeoDistributionItem[]>([]);
const hotAuthors = ref<HotAuthor[]>([]);
const tagCloudData = ref<TagCloudItem[]>([]);
const categoryTimeline = ref<CategoryTimelineResponse>({});

// 格式化数字
function formatNumber(num: number): string {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万';
  }
  return num.toString();
}

// 初始化地域分布图
function initGeoChart() {
  if (!geoChartRef.value) return;
  geoChart = echarts.init(geoChartRef.value);
  updateGeoChart();
}

function updateGeoChart() {
  if (!geoChart) return;
  
  const data = geoData.value.map(item => ({
    name: item.location,
    value: item.count,
    sentiment: item.avg_sentiment
  }));

  geoChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params: any) => {
        const d = params[0].data;
        return `<b>${d.name}</b><br/>文章数: ${d.value}<br/>平均情感: ${d.sentiment > 0.5 ? '积极' : d.sentiment < 0.5 ? '消极' : '中性'}`;
      }
    },
    grid: { left: 60, right: 20, top: 20, bottom: 20 },
    xAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    yAxis: { 
      type: 'category', 
      data: data.map(d => d.name).reverse(),
      axisLabel: { fontSize: 11 }
    },
    series: [{
      type: 'bar',
      data: data.reverse(),
      itemStyle: {
        color: (params: any) => {
          const sentiment = params.data.sentiment;
          if (sentiment > 0.6) return '#52c41a';
          if (sentiment < 0.4) return '#f5222d';
          return '#1890ff';
        }
      },
      label: { show: true, position: 'right', fontSize: 10 }
    }]
  });
}

// 初始化热门作者图
function initAuthorChart() {
  if (!authorChartRef.value) return;
  authorChart = echarts.init(authorChartRef.value);
  updateAuthorChart();
}

function updateAuthorChart() {
  if (!authorChart) return;
  
  const data = hotAuthors.value.slice(0, 10).map(item => ({
    name: item.author,
    value: item.hot_score,
    article_count: item.article_count,
    views: item.total_views
  }));

  authorChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const d = params.data;
        return `<b>${d.name}</b><br/>热度: ${d.value}<br/>文章: ${d.article_count}篇<br/>阅读: ${formatNumber(d.views)}`;
      }
    },
    grid: { left: 60, right: 20, top: 20, bottom: 20 },
    xAxis: { type: 'value', show: false },
    yAxis: { 
      type: 'category', 
      data: data.map(d => d.name).reverse(),
      axisLabel: { fontSize: 11 }
    },
    series: [{
      type: 'bar',
      data: data.reverse(),
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: '#63b2ee' },
          { offset: 1, color: '#1890ff' }
        ])
      },
      label: { show: true, position: 'right', fontSize: 10, formatter: '{c}' }
    }]
  });
}

// 初始化标签云
function initTagCloud() {
  if (!tagCloudRef.value) return;
  tagCloudChart = echarts.init(tagCloudRef.value);
  updateTagCloud();
}

function updateTagCloud() {
  if (!tagCloudChart) return;
  
  // 使用散点图模拟标签云
  const data = tagCloudData.value.slice(0, 30).map((tag, idx) => ({
    name: tag.name,
    value: [
      Math.random() * 100,  // x位置
      Math.random() * 100,  // y位置
      tag.weight * 5        // 气泡大小
    ],
    itemStyle: {
      color: `hsl(${Math.random() * 360}, 70%, 60%)`
    }
  }));

  tagCloudChart.setOption({
    tooltip: {
      formatter: (params: any) => `<b>${params.data.name}</b><br/>出现次数: ${params.data.value[2] / 5}`
    },
    grid: { top: 10, bottom: 10, left: 10, right: 10 },
    xAxis: { type: 'value', show: false, min: 0, max: 100 },
    yAxis: { type: 'value', show: false, min: 0, max: 100 },
    series: [{
      type: 'scatter',
      data: data,
      symbolSize: (data: number[]) => data[2],
      label: {
        show: true,
        formatter: '{b}',
        fontSize: 12,
        color: '#333'
      },
      itemStyle: { opacity: 0.8 }
    }]
  });
}

// 初始化分类趋势
function initCategoryTrend() {
  if (!categoryTrendRef.value) return;
  categoryTrendChart = echarts.init(categoryTrendRef.value);
  updateCategoryTrend();
}

function updateCategoryTrend() {
  if (!categoryTrendChart) return;
  
  const categories = Object.keys(categoryTimeline.value);
  if (categories.length === 0) {
    categoryTrendChart.setOption({
      title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#999' } }
    }, true);
    return;
  }
  
  // 取前5个分类
  const topCategories = categories.slice(0, 5);
  
  const series = topCategories.map(cat => ({
    name: cat,
    type: 'line',
    smooth: true,
    data: categoryTimeline.value[cat].map(item => [item.date, item.count]),
    showSymbol: false
  }));

  categoryTrendChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { 
      data: topCategories, 
      bottom: 0, 
      itemWidth: 12, 
      itemHeight: 12,
      textStyle: { fontSize: 10 }
    },
    grid: { left: 40, right: 10, top: 20, bottom: 40 },
    xAxis: { 
      type: 'time', 
      axisLabel: { fontSize: 9, formatter: '{MM-dd}' }
    },
    yAxis: { type: 'value', axisLabel: { fontSize: 10 } },
    series
  }, true);
}

// 初始化字数分布
function initWordDist() {
  if (!wordDistRef.value) return;
  wordDistChart = echarts.init(wordDistRef.value);
  updateWordDist();
}

function updateWordDist() {
  if (!wordDistChart || !contentStats.value) return;
  
  const dist = contentStats.value.word_distribution;
  
  wordDistChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, itemWidth: 12, itemHeight: 12 },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['50%', '45%'],
      data: [
        { name: '短文(<500字)', value: dist.short, itemStyle: { color: '#91cc75' } },
        { name: '中等(500-1500字)', value: dist.medium, itemStyle: { color: '#fac858' } },
        { name: '长文(>1500字)', value: dist.long, itemStyle: { color: '#ee6666' } }
      ],
      label: {
        formatter: '{b}\n{c}篇 ({d}%)',
        fontSize: 11
      }
    }]
  });
}

// 加载所有数据
async function loadAllData() {
  loading.value = true;
  try {
    const [
      geoRes,
      authorRes,
      tagRes,
      timelineRes,
      statsRes
    ] = await Promise.all([
      fetchGeoDistribution(30),
      fetchHotAuthors(30, 10),
      fetchTagCloud(50),
      fetchCategoryTimeline(30),
      fetchContentStats()
    ]);

    if (geoRes.data) geoData.value = geoRes.data.distribution;
    if (authorRes.data) hotAuthors.value = authorRes.data;
    if (tagRes.data) tagCloudData.value = tagRes.data;
    if (timelineRes.data) categoryTimeline.value = timelineRes.data;
    if (statsRes.data) contentStats.value = statsRes.data;

    // 更新图表
    updateGeoChart();
    updateAuthorChart();
    updateTagCloud();
    updateCategoryTrend();
    updateWordDist();
  } catch (error) {
    console.error('加载数据失败:', error);
    message.error('加载数据失败');
  } finally {
    loading.value = false;
  }
}

function refreshAll() {
  loadAllData();
  message.success('数据已刷新');
}

// 响应式处理
function handleResize() {
  geoChart?.resize();
  authorChart?.resize();
  tagCloudChart?.resize();
  categoryTrendChart?.resize();
  wordDistChart?.resize();
}

onMounted(() => {
  initGeoChart();
  initAuthorChart();
  initTagCloud();
  initCategoryTrend();
  initWordDist();
  loadAllData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  geoChart?.dispose();
  authorChart?.dispose();
  tagCloudChart?.dispose();
  categoryTrendChart?.dispose();
  wordDistChart?.dispose();
});
</script>

<style scoped>
.analysis-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 4px;
}

.header-card :deep(.n-card__content) {
  padding: 12px 16px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.stat-card :deep(.n-card__content) {
  padding: 16px;
  text-align: center;
}

.split-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.chart-card {
  min-height: 320px;
}

.chart-card :deep(.n-card__content) {
  padding: 12px;
}

.chart {
  height: 260px;
}

.chart-large {
  height: 300px;
}

@media (max-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .split-layout {
    grid-template-columns: 1fr;
  }
}
</style>
