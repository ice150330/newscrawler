<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb-4">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card">
          <div class="stat-icon bg-primary">
            <el-icon :size="28"><Document /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ formatNumber(statsStore.stats.totalArticles) }}</div>
            <div class="stat-label">总文章数</div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card">
          <div class="stat-icon bg-success">
            <el-icon :size="28"><Calendar /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ formatNumber(statsStore.stats.todayArticles) }}</div>
            <div class="stat-label">今日采集</div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card">
          <div class="stat-icon bg-warning">
            <el-icon :size="28"><Smile /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ statsStore.positiveRate }}%</div>
            <div class="stat-label">正面占比</div>
          </div>
        </div>
      </el-col>
      
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card">
          <div class="stat-icon bg-info">
            <el-icon :size="28"><Cpu /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ spiderStore.totalCount }}</div>
            <div class="stat-label">爬虫数量</div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 图表区域 -->
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12" class="mb-4">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>情感趋势</span>
              <el-radio-group v-model="trendDays" size="small" @change="loadTrend">
                <el-radio-button :label="7">近7天</el-radio-button>
                <el-radio-button :label="30">近30天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div class="chart-container">
            <v-chart class="chart" :option="sentimentOption" autoresize />
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :lg="12" class="mb-4">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>情感分布</span>
            </div>
          </template>
          <div class="chart-container">
            <v-chart class="chart" :option="pieOption" autoresize />
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12" class="mb-4">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>数据来源</span>
            </div>
          </template>
          <div class="chart-container">
            <v-chart class="chart" :option="sourceOption" autoresize />
          </div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :lg="12" class="mb-4">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>热门关键词</span>
            </div>
          </template>
          <div class="chart-container">
            <v-chart class="chart" :option="wordCloudOption" autoresize />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import * as echarts from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart, BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent, LegendComponent, TitleComponent, GraphicComponent } from 'echarts/components'
import { useStatsStore } from '@/stores/stats'
import { useSpiderStore } from '@/stores/spider'

// 注册必要的组件
const { use } = echarts
use([CanvasRenderer, LineChart, PieChart, BarChart, GridComponent, TooltipComponent, LegendComponent, TitleComponent, GraphicComponent])

const statsStore = useStatsStore()
const spiderStore = useSpiderStore()
const trendDays = ref(7)

// 格式化数字
const formatNumber = (num) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + '万'
  }
  return num.toString()
}

// 情感趋势图配置
const sentimentOption = computed(() => {
  const data = statsStore.sentimentTrend
  const dates = data.map(item => item.date)
  
  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['正面', '负面', '中性'] },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: dates },
    yAxis: { type: 'value' },
    series: [
      { name: '正面', type: 'line', data: data.map(item => item.positive), smooth: true },
      { name: '负面', type: 'line', data: data.map(item => item.negative), smooth: true },
      { name: '中性', type: 'line', data: data.map(item => item.neutral), smooth: true },
    ],
  }
})

// 饼图配置
const pieOption = computed(() => {
  const sentiment = statsStore.stats.sentiment
  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    legend: { orient: 'vertical', left: 'left' },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        label: { show: false, position: 'center' },
        emphasis: { label: { show: true, fontSize: 20, fontWeight: 'bold' } },
        data: [
          { value: sentiment.positive || 0, name: '正面', itemStyle: { color: '#67c23a' } },
          { value: sentiment.negative || 0, name: '负面', itemStyle: { color: '#f56c6c' } },
          { value: sentiment.neutral || 0, name: '中性', itemStyle: { color: '#909399' } },
        ],
      },
    ],
  }
})

// 来源柱状图
const sourceOption = computed(() => {
  const sources = statsStore.sourceList
  return {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: sources.map(s => s.name) },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: sources.map(s => s.count),
      itemStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: '#83bff6' },
            { offset: 0.5, color: '#188df0' },
            { offset: 1, color: '#188df0' },
          ],
        },
      },
    }],
  }
})

// 词云图配置
const wordCloudOption = computed(() => {
  const words = statsStore.hotKeywords.slice(0, 20)
  // 简单的散点图模拟词云
  return {
    tooltip: { show: true },
    series: [{
      type: 'scatter',
      symbolSize: function (data) {
        return Math.sqrt(data[2]) * 5
      },
      data: words.map((w, i) => [i % 5, Math.floor(i / 5), w.count, w.word]),
      label: {
        show: true,
        formatter: function (param) {
          return param.data[3]
        },
      },
    }],
  }
})

// 加载数据
const loadData = async () => {
  await statsStore.fetchStats()
  await spiderStore.fetchSpiders()
  await loadTrend()
  await statsStore.fetchHotKeywords()
}

const loadTrend = async () => {
  await statsStore.fetchSentimentTrend(trendDays.value)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped lang="scss">
.dashboard {
  padding: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart {
  width: 100%;
  height: 350px;
}
</style>
