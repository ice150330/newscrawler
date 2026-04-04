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

      <!-- 异常事件检测 -->
      <n-card title="⚠️ 异常事件检测" size="small" class="anomaly-card">
        <template #header-extra>
          <n-tag :type="anomalies.length > 0 ? 'error' : 'success'" size="small">
            {{ anomalies.length > 0 ? `${anomalies.length} 个异常` : '无异常' }}
          </n-tag>
        </template>
        <n-scrollbar class="anomaly-scroll">
          <n-empty v-if="anomalies.length === 0" description="近期数据正常，未检测到异常" class="py-8" />
          <n-timeline v-else class="anomaly-timeline">
            <n-timeline-item
              v-for="anomaly in anomalies"
              :key="`${anomaly.date}-${anomaly.type}`"
              :type="anomaly.severity === 'high' ? 'error' : 'warning'"
            >
              <n-thing>
                <template #header>
                  <div class="flex items-center gap-2">
                    <n-tag :type="getAnomalyTypeColor(anomaly.type)" size="tiny">
                      {{ anomaly.type_name }}
                    </n-tag>
                    <span class="text-xs text-gray-500">{{ anomaly.date }}</span>
                    <n-tag v-if="anomaly.severity === 'high'" type="error" size="tiny">严重</n-tag>
                  </div>
                </template>
                <template #description>
                  <p class="text-sm text-gray-600 mt-1">{{ anomaly.description }}</p>
                  <n-button 
                    v-if="anomaly.keyword"
                    size="tiny" 
                    type="primary" 
                    text
                    class="mt-2"
                    @click="handleViewKeywordArticles(anomaly.keyword)"
                  >
                    查看相关文章
                  </n-button>
                  <n-button 
                    v-else-if="anomaly.type === 'article_spike'"
                    size="tiny" 
                    type="primary" 
                    text
                    class="mt-2"
                    @click="handleViewDateArticles(anomaly.date)"
                  >
                    查看当日文章
                  </n-button>
                </template>
              </n-thing>
            </n-timeline-item>
          </n-timeline>
        </n-scrollbar>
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
import { ref, onMounted, onUnmounted, h } from 'vue';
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
  type AnomalyEvent,
  type RelatedArticle
} from '@/service/api/mining';

const IconifyIcon = Icon;
const message = useMessage();

// 图表引用
const indicesChartRef = ref<HTMLDivElement | null>(null);
const networkChartRef = ref<HTMLDivElement | null>(null);

// 图表实例
let indicesChart: echarts.ECharts | null = null;
let networkChart: echarts.ECharts | null = null;

// 数据状态
const indexDays = ref(7);
const indicesData = ref<SentimentIndex[]>([]);
const networkData = ref<CooccurrenceData>({ nodes: [], edges: [], total_keywords: 0, filtered_keywords: 0, total_edges: 0 });
const anomalies = ref<AnomalyEvent[]>([]);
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

// 获取异常类型颜色
function getAnomalyTypeColor(type: string) {
  const map: Record<string, any> = {
    article_spike: 'error',
    sentiment_shift: 'warning',
    keyword_burst: 'info'
  };
  return map[type] || 'default';
}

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
  if (!networkChart || !networkData.value.nodes.length) {
    networkChart?.setOption({
      title: {
        text: '数据不足，无法生成共现网络',
        left: 'center',
        top: 'center',
        textStyle: { color: '#999', fontSize: 14 }
      },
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
      anomalies.value = res.data;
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

function handleViewDateArticles(date: string) {
  message.info(`查看 ${date} 的文章列表功能待实现`);
}

// 响应式处理
function handleResize() {
  indicesChart?.resize();
  networkChart?.resize();
}

onMounted(() => {
  initIndicesChart();
  initNetworkChart();
  loadAllData();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  indicesChart?.dispose();
  networkChart?.dispose();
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
  grid-template-columns: 1.2fr 0.8fr;
  gap: 12px;
}

@media (max-width: 1024px) {
  .split-layout {
    grid-template-columns: 1fr;
  }
}

.network-card {
  min-height: 450px;
}

.network-card :deep(.n-card__content) {
  padding: 12px;
}

.chart-network {
  height: 380px;
}

.network-legend {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
  display: flex;
  justify-content: center;
}

.anomaly-card {
  min-height: 450px;
}

.anomaly-card :deep(.n-card__content) {
  padding: 12px;
}

.anomaly-scroll {
  height: 380px;
}

.anomaly-timeline {
  padding: 8px;
}
</style>
