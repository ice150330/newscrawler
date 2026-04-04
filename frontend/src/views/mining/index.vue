<template>
  <div class="mining-container">
    <!-- 页面标题 -->
    <n-card size="small" class="header-card">
      <div class="flex-between">
        <div class="flex items-center gap-3">
          <span class="text-xl font-medium">🔍 深度洞察</span>
          <n-tag type="info" size="small">数据挖掘</n-tag>
        </div>
        <n-space>
          <n-button size="small" :loading="refreshing" @click="handleRefresh">
            <iconify-icon icon="ep:refresh" class="mr-1" />
            刷新数据
          </n-button>
          <n-button size="small" type="primary" @click="handleUpdateIndices">
            <iconify-icon icon="ep:data-analysis" class="mr-1" />
            更新指数
          </n-button>
        </n-space>
      </div>
    </n-card>

    <!-- 舆情指数趋势 -->
    <n-card title="📈 舆情指数趋势" size="small" class="chart-card">
      <template #header-extra>
        <n-radio-group v-model:value="indexDays" size="small" @update:value="handleDaysChange">
          <n-radio-button :value="7">7天</n-radio-button>
          <n-radio-button :value="14">14天</n-radio-button>
          <n-radio-button :value="30">30天</n-radio-button>
        </n-radio-group>
      </template>
      <div ref="indicesChartRef" class="chart-large"></div>
      <div class="chart-legend">
        <n-space>
          <n-tag size="small" color="red">焦虑指数: 负面情感占比 + 负面强度</n-tag>
          <n-tag size="small" color="green">乐观指数: 正面情感占比 + 正面强度</n-tag>
          <n-tag size="small" color="blue">关注指数: 文章数量 + 增长趋势</n-tag>
        </n-space>
      </div>
    </n-card>

    <!-- 下方两栏布局 -->
    <div class="split-layout">
      <!-- 关键词共现网络 -->
      <n-card title="🔗 关键词共现网络" size="small" class="network-card">
        <template #header-extra>
          <n-space>
            <n-tooltip>
              <template #trigger>
                <n-switch v-model:value="showAllEdges" size="small" @update:value="handleEdgeFilterChange">
                  <template #checked>显示全部</template>
                  <template #unchecked>仅强关联</template>
                </n-switch>
              </template>
              是否显示所有共现关系
            </n-tooltip>
            <n-button size="tiny" @click="refreshNetwork">
              <iconify-icon icon="ep:refresh" />
            </n-button>
          </n-space>
        </template>
        <div ref="networkChartRef" class="chart-network"></div>
        <div class="network-legend">
          <n-space size="small">
            <n-tag size="tiny" color="success">正面</n-tag>
            <n-tag size="tiny" color="warning">中性</n-tag>
            <n-tag size="tiny" color="error">负面</n-tag>
            <span class="text-xs text-gray-400">点击节点查看相关文章</span>
          </n-space>
        </div>
      </n-card>

      <!-- 异常事件检测 - 图表展示 -->
      <n-card title="⚠️ 异常事件检测" size="small" class="anomaly-card">
        <template #header-extra>
          <n-space>
            <n-tag v-if="anomalyStats.high > 0" type="error" size="small">
              {{ anomalyStats.high }} 个严重
            </n-tag>
            <n-tag v-if="anomalyStats.medium > 0" type="warning" size="small">
              {{ anomalyStats.medium }} 个中等
            </n-tag>
            <n-tag v-if="anomalyStats.total === 0" type="success" size="small">
              无异常
            </n-tag>
          </n-space>
        </template>
        
        <!-- 异常散点图 -->
        <div ref="anomalyChartRef" class="chart-anomaly"></div>
        
        <!-- 图例说明 -->
        <div class="anomaly-legend">
          <n-space size="small" align="center">
            <span class="text-xs text-gray-500">异常类型:</span>
            <n-tag size="tiny" color="blue">文章数</n-tag>
            <n-tag size="tiny" color="purple">情感突变</n-tag>
            <n-tag size="tiny" color="orange">关键词</n-tag>
            <n-divider vertical style="margin: 0 4px;" />
            <span class="text-xs text-gray-500">严重程度:</span>
            <span class="text-xs"><span class="dot red"></span>严重</span>
            <span class="text-xs"><span class="dot yellow"></span>中等</span>
          </n-space>
        </div>
        
        <!-- 选中异常详情 -->
        <div v-if="selectedAnomaly" class="anomaly-detail">
          <n-divider style="margin: 8px 0;" />
          <div class="flex items-center gap-2 mb-2">
            <n-tag :type="selectedAnomaly.severity === 'high' ? 'error' : 'warning'" size="small">
              {{ selectedAnomaly.type_name }}
            </n-tag>
            <span class="text-xs text-gray-500">{{ selectedAnomaly.date }}</span>
          </div>
          <p class="text-sm text-gray-600">{{ selectedAnomaly.description }}</p>
          <div class="mt-2 flex gap-2">
            <n-tag size="tiny" color="blue">实际值: {{ selectedAnomaly.value }}</n-tag>
            <n-tag size="tiny" color="green">期望值: {{ selectedAnomaly.expected }}</n-tag>
            <n-tag v-if="selectedAnomaly.deviation" size="tiny" color="orange">
              偏差: {{ selectedAnomaly.deviation > 0 ? '+' : '' }}{{ selectedAnomaly.deviation }}
            </n-tag>
          </div>
          <n-button 
            v-if="selectedAnomaly.keyword" 
            size="tiny" 
            type="primary" 
            class="mt-2"
            @click="handleViewKeywordArticles(selectedAnomaly.keyword)"
          >
            查看相关文章
          </n-button>
        </div>
      </n-card>
    </div>

    <!-- 关键词文章弹窗 -->
    <n-modal
      v-model:show="showArticleModal"
      :title="`关键词「${selectedKeyword}」相关文章`"
      preset="card"
      style="width: 800px; max-width: 90vw"
    >
      <n-data-table
        :columns="articleColumns"
        :data="keywordArticles"
        :loading="loadingArticles"
        size="small"
        striped
      />
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useMessage, NTag } from 'naive-ui';
import * as echarts from 'echarts';
import { Icon } from '@iconify/vue';
import {
  fetchSentimentIndices,
  fetchKeywordCooccurrence,
  fetchAnomalies,
  fetchArticlesByKeyword,
  updateIndices,
  type SentimentIndex,
  type CooccurrenceData,
  type AnomalyScatterData,
  type AnomalyResponse,
  type RelatedArticle
} from '@/service/api/mining';

const IconifyIcon = Icon;
const message = useMessage();

// 图表引用
const indicesChartRef = ref<HTMLDivElement | null>(null);
const networkChartRef = ref<HTMLDivElement | null>(null);
const anomalyChartRef = ref<HTMLDivElement | null>(null);

// 图表实例
let indicesChart: echarts.ECharts | null = null;
let networkChart: echarts.ECharts | null = null;
let anomalyChart: echarts.ECharts | null = null;

// 数据状态
const indexDays = ref(7);
const indicesData = ref<SentimentIndex[]>([]);
const networkData = ref<CooccurrenceData>({ nodes: [], edges: [], total_keywords: 0, filtered_keywords: 0, total_edges: 0 });
const anomalyScatterData = ref<AnomalyScatterData[]>([]);
const anomalyStats = ref({ total: 0, high: 0, medium: 0, days_analyzed: 0, baseline_days: 0 });
const selectedAnomaly = ref<AnomalyScatterData | null>(null);
const showAllEdges = ref(false);
const refreshing = ref(false);

// 弹窗状态
const showArticleModal = ref(false);
const selectedKeyword = ref('');
const keywordArticles = ref<RelatedArticle[]>([]);
const loadingArticles = ref(false);

// 表格列配置
const articleColumns = [
  { title: 'ID', key: 'id', width: 60 },
  { title: '标题', key: 'title', ellipsis: { tooltip: true } },
  { title: '来源', key: 'source', width: 120 },
  { title: '情感', key: 'sentiment', width: 80, render: (row: RelatedArticle) => {
    const type = row.sentiment === 'positive' ? 'success' : row.sentiment === 'negative' ? 'error' : 'default';
    const text = row.sentiment === 'positive' ? '正面' : row.sentiment === 'negative' ? '负面' : '中性';
    return h(NTag, { type, size: 'tiny' }, text);
  }},
  { title: '时间', key: 'crawl_time', width: 180, render: (row: RelatedArticle) => {
    return row.crawl_time ? new Date(row.crawl_time).toLocaleString() : '-';
  }}
];

// 初始化舆情指数图表
function initIndicesChart() {
  if (!indicesChartRef.value) return;
  
  indicesChart = echarts.init(indicesChartRef.value);
  updateIndicesChart();
}

// 更新舆情指数图表
function updateIndicesChart() {
  if (!indicesChart || indicesData.value.length === 0) return;

  const dates = indicesData.value.map(d => d.date.slice(5));
  const anxietyData = indicesData.value.map(d => d.anxiety_index);
  const optimismData = indicesData.value.map(d => d.optimism_index);
  const attentionData = indicesData.value.map(d => d.attention_index);

  indicesChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross' },
      formatter: (params: any[]) => {
        let html = `<div style="font-weight:bold;margin-bottom:5px">${params[0].axisValue}</div>`;
        params.forEach(p => {
          html += `<div style="display:flex;align-items:center;gap:8px">
            <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${p.color}"></span>
            <span>${p.seriesName}: <b>${p.value}</b></span>
          </div>`;
        });
        const data = indicesData.value[params[0].dataIndex];
        html += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid #eee;font-size:12px;color:#666">
          文章数: ${data.article_count} | 正:${data.positive_count} 负:${data.negative_count} 中:${data.neutral_count}
        </div>`;
        return html;
      }
    },
    legend: {
      data: ['焦虑指数', '乐观指数', '关注指数'],
      bottom: 0,
      itemWidth: 12,
      itemHeight: 12,
      textStyle: { fontSize: 11 }
    },
    grid: {
      left: 8,
      right: 8,
      top: 16,
      bottom: 32,
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates,
      axisLabel: { fontSize: 10, color: '#8c8c8c' },
      axisLine: { lineStyle: { color: '#e8e8e8' } }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLabel: { fontSize: 10, color: '#8c8c8c' },
      splitLine: { lineStyle: { color: '#f5f5f5', type: 'dashed' } }
    },
    series: [
      {
        name: '焦虑指数',
        type: 'line',
        smooth: true,
        data: anxietyData,
        itemStyle: { color: '#f5222d' },
        lineStyle: { width: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(245, 34, 45, 0.3)' },
            { offset: 1, color: 'rgba(245, 34, 45, 0.05)' }
          ])
        },
        showSymbol: false
      },
      {
        name: '乐观指数',
        type: 'line',
        smooth: true,
        data: optimismData,
        itemStyle: { color: '#52c41a' },
        lineStyle: { width: 2 },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(82, 196, 26, 0.3)' },
            { offset: 1, color: 'rgba(82, 196, 26, 0.05)' }
          ])
        },
        showSymbol: false
      },
      {
        name: '关注指数',
        type: 'line',
        smooth: true,
        data: attentionData,
        itemStyle: { color: '#1890ff' },
        lineStyle: { width: 2, type: 'dashed' },
        showSymbol: false
      }
    ]
  });
}

// 初始化共现网络图
function initNetworkChart() {
  if (!networkChartRef.value) return;
  
  networkChart = echarts.init(networkChartRef.value);
  updateNetworkChart();

  // 点击事件
  networkChart.on('click', (params: any) => {
    if (params.dataType === 'node') {
      handleViewKeywordArticles(params.data.name);
    }
  });
}

// 更新共现网络图
function updateNetworkChart() {
  if (!networkChart) return;
  
  if (!networkData.value.nodes.length) {
    networkChart.setOption({
      title: {
        text: '数据不足\n无法生成共现网络',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
      tooltip: { show: false },
      series: []
    }, true);
    return;
  }

  const minCooccurrence = showAllEdges.value ? 1 : 2;
  const filteredEdges = networkData.value.edges.filter(e => e.value >= minCooccurrence);

  networkChart.setOption({
    title: { show: false },
    tooltip: {
      formatter: (params: any) => {
        if (params.dataType === 'node') {
          return `<b>${params.data.name}</b><br/>频次: ${params.data.value}<br/>情感: ${params.data.sentiment === 'positive' ? '正面' : params.data.sentiment === 'negative' ? '负面' : '中性'}`;
        }
        return `<b>${params.data.source} - ${params.data.target}</b><br/>共现次数: ${params.data.value}`;
      }
    },
    animationDuration: 1500,
    animationEasingUpdate: 'quinticInOut',
    series: [
      {
        type: 'graph',
        layout: 'force',
        data: networkData.value.nodes,
        links: filteredEdges,
        roam: true,
        label: {
          show: true,
          position: 'bottom',
          formatter: '{b}',
          fontSize: 10
        },
        force: {
          repulsion: 300,
          edgeLength: [50, 150],
          gravity: 0.1
        },
        emphasis: {
          focus: 'adjacency',
          lineStyle: { width: 4 }
        },
        lineStyle: {
          color: 'source',
          curveness: 0.2,
          opacity: 0.6
        }
      }
    ]
  }, true);
}

// 初始化异常散点图
function initAnomalyChart() {
  if (!anomalyChartRef.value) return;
  
  anomalyChart = echarts.init(anomalyChartRef.value);
  updateAnomalyChart();

  // 点击事件
  anomalyChart.on('click', (params: any) => {
    if (params.componentType === 'series') {
      const data = anomalyScatterData.value[params.dataIndex];
      selectedAnomaly.value = data;
    }
  });
}

// 更新异常散点图
function updateAnomalyChart() {
  if (!anomalyChart) return;

  // 计算日期范围（用于X轴）
  const now = Date.now();
  const daysMs = indexDays.value * 86400000;
  const minTime = now - daysMs;
  const maxTime = now + 86400000;

  if (!anomalyScatterData.value.length) {
    // 无数据时显示空状态，但保留坐标轴
    anomalyChart.setOption({
      title: {
        text: '近期数据正常\n未检测到异常',
        left: 'center',
        top: 'center',
        textStyle: { color: '#52c41a', fontSize: 16, fontWeight: 'normal' }
      },
      tooltip: { show: false },
      grid: {
        left: 8,
        right: 8,
        top: 16,
        bottom: 8,
        containLabel: true
      },
      xAxis: {
        type: 'time',
        min: minTime,
        max: maxTime,
        axisLabel: { 
          fontSize: 10, 
          color: '#8c8c8c',
          formatter: '{MM}-{dd}'
        },
        axisLine: { lineStyle: { color: '#e8e8e8' } },
        splitLine: { show: false }
      },
      yAxis: {
        type: 'category',
        data: ['关键词突现', '情感突变', '文章数异常'],
        axisLabel: { fontSize: 11, color: '#666' },
        axisLine: { show: false },
        axisTick: { show: false },
        splitLine: { lineStyle: { color: '#f0f0f0', type: 'dashed' } }
      },
      series: []
    }, true);
    return;
  }

  // 有数据时的正常显示
  const timestamps = anomalyScatterData.value.map(d => d.timestamp);
  const dataMinTime = Math.min(...timestamps);
  const dataMaxTime = Math.max(...timestamps);
  const padding = (dataMaxTime - dataMinTime) * 0.1 || 86400000;

  // 按类型分组数据
  const articleSpikes = anomalyScatterData.value.filter(d => d.type === 'article_spike' || d.type === 'article_drop');
  const sentimentShifts = anomalyScatterData.value.filter(d => d.type === 'sentiment_shift');
  const keywordBursts = anomalyScatterData.value.filter(d => d.type === 'keyword_burst');

  anomalyChart.setOption({
    title: { show: false },
    tooltip: {
      trigger: 'item',
      formatter: (params: any) => {
        const data = params.data as AnomalyScatterData;
        return `<div style="font-weight:bold">${data.date}</div>
                <div style="color:${params.color};margin:4px 0">${data.type_name}</div>
                <div style="font-size:12px">${data.description}</div>
                <div style="font-size:11px;color:#999;margin-top:4px">点击查看详情</div>`;
      }
    },
    grid: {
      left: 8,
      right: 8,
      top: 16,
      bottom: 8,
      containLabel: true
    },
    xAxis: {
      type: 'time',
      min: Math.min(dataMinTime - padding, minTime),
      max: Math.max(dataMaxTime + padding, maxTime),
      axisLabel: { 
        fontSize: 10, 
        color: '#8c8c8c',
        formatter: '{MM}-{dd}'
      },
      axisLine: { lineStyle: { color: '#e8e8e8' } },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: ['关键词突现', '情感突变', '文章数异常'],
      axisLabel: { fontSize: 11, color: '#666' },
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0', type: 'dashed' } }
    },
    series: [
      // 文章数异常
      {
        name: '文章数异常',
        type: 'scatter',
        data: articleSpikes.map(d => ({
          value: [d.timestamp, '文章数异常'],
          ...d
        })),
        symbolSize: (data: any) => data.symbolSize,
        itemStyle: {
          color: (params: any) => {
            return params.data.severity === 'high' ? '#f5222d' : '#ff7875';
          }
        }
      },
      // 情感突变
      {
        name: '情感突变',
        type: 'scatter',
        data: sentimentShifts.map(d => ({
          value: [d.timestamp, '情感突变'],
          ...d
        })),
        symbolSize: (data: any) => data.symbolSize,
        itemStyle: {
          color: (params: any) => {
            return params.data.severity === 'high' ? '#722ed1' : '#b37feb';
          }
        }
      },
      // 关键词突现
      {
        name: '关键词突现',
        type: 'scatter',
        data: keywordBursts.map(d => ({
          value: [d.timestamp, '关键词突现'],
          ...d
        })),
        symbolSize: (data: any) => data.symbolSize,
        itemStyle: {
          color: (params: any) => {
            return params.data.severity === 'high' ? '#fa8c16' : '#ffc53d';
          }
        }
      }
    ]
  }, true);
}

// 加载所有数据
async function loadAllData() {
  refreshing.value = true;
  try {
    await Promise.all([
      loadIndices(),
      loadNetwork(),
      loadAnomalies()
    ]);
  } finally {
    refreshing.value = false;
  }
}

// 加载舆情指数
async function loadIndices() {
  try {
    const res = await fetchSentimentIndices(indexDays.value);
    if (res.data) {
      indicesData.value = res.data;
      updateIndicesChart();
    }
  } catch (error) {
    console.error('加载舆情指数失败:', error);
  }
}

// 加载共现网络
async function loadNetwork() {
  try {
    const res = await fetchKeywordCooccurrence(indexDays.value, 1, 50);
    if (res.data) {
      networkData.value = res.data;
      updateNetworkChart();
    }
  } catch (error) {
    console.error('加载共现网络失败:', error);
  }
}

// 加载异常事件
async function loadAnomalies() {
  try {
    const res = await fetchAnomalies(indexDays.value);
    if (res.data) {
      const data = res.data as AnomalyResponse;
      anomalyScatterData.value = data.scatter_data;
      anomalyStats.value = data.stats;
      selectedAnomaly.value = null;
      updateAnomalyChart();
    }
  } catch (error) {
    console.error('加载异常事件失败:', error);
  }
}

// 事件处理
function handleDaysChange() {
  loadAllData();
}

function handleRefresh() {
  loadAllData();
  message.success('数据已刷新');
}

function handleEdgeFilterChange() {
  updateNetworkChart();
}

function refreshNetwork() {
  loadNetwork();
}

async function handleUpdateIndices() {
  try {
    await updateIndices(indexDays.value);
    message.success('指数已更新');
    loadIndices();
  } catch (error) {
    message.error('更新指数失败');
  }
}

async function handleViewKeywordArticles(keyword: string) {
  selectedKeyword.value = keyword;
  showArticleModal.value = true;
  loadingArticles.value = true;
  try {
    const res = await fetchArticlesByKeyword(keyword, indexDays.value, 20);
    if (res.data) {
      keywordArticles.value = res.data;
    }
  } catch (error) {
    console.error('加载相关文章失败:', error);
  } finally {
    loadingArticles.value = false;
  }
}

// 响应式处理
function handleResize() {
  indicesChart?.resize();
  networkChart?.resize();
  anomalyChart?.resize();
}

onMounted(() => {
  initIndicesChart();
  initNetworkChart();
  initAnomalyChart();
  loadAllData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  indicesChart?.dispose();
  networkChart?.dispose();
  anomalyChart?.dispose();
});
</script>

<style scoped>
.mining-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 4px;
}

.header-card :deep(.n-card__content) {
  padding: 12px 16px;
}

.chart-card {
  min-height: 360px;
}

.chart-card :deep(.n-card__content) {
  padding: 12px;
}

.chart-large {
  height: 280px;
}

.chart-legend {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}

.split-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  align-items: stretch;
}

@media (max-width: 1024px) {
  .split-layout {
    grid-template-columns: 1fr;
  }
}

.network-card,
.anomaly-card {
  min-height: 500px;
  display: flex;
  flex-direction: column;
}

.network-card :deep(.n-card__content),
.anomaly-card :deep(.n-card__content) {
  padding: 12px;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.chart-network,
.chart-anomaly {
  flex: 1;
  min-height: 350px;
}

.network-legend {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: center;
  flex-shrink: 0;
}

.anomaly-legend {
  margin-top: 8px;
  padding: 8px;
  background: #f8f8f8;
  border-radius: 4px;
}

.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 4px;
}

.dot.red {
  background: #f5222d;
}

.dot.yellow {
  background: #faad14;
}

.anomaly-detail {
  padding: 8px;
  background: #f8f8f8;
  border-radius: 8px;
  margin-top: 8px;
}
</style>
