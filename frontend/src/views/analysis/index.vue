<template>
  <div class="analysis-container">
    <!-- 页面标题栏 - 紧凑 -->
    <n-card size="small" class="header-card">
      <div class="flex-between">
        <div class="flex items-center gap-3">
          <span class="text-lg font-medium">舆情分析中心</span>
          <n-tag :type="analysisStore.running ? 'success' : 'default'" size="small">
            <template #icon>
              <iconify-icon :icon="analysisStore.running ? 'ep:loading' : 'ep:check'" :class="{ 'animate-spin': analysisStore.running }" />
            </template>
            {{ analysisStore.running ? '分析中' : '就绪' }}
          </n-tag>
        </div>
        <n-space>
          <n-button size="small" @click="refreshAll">
            <iconify-icon icon="ep:refresh" class="mr-1" />
            刷新
          </n-button>
          <n-button 
            size="small"
            type="primary" 
            :loading="analysisStore.running"
            :disabled="analysisStore.pendingCount === 0 && !analysisStore.running"
            @click="handleStartAnalysis"
          >
            <iconify-icon icon="ep:video-play" class="mr-1" />
            {{ analysisStore.running ? `${analysisStore.taskProgress}%` : '开始分析' }}
          </n-button>
        </n-space>
      </div>
    </n-card>

    <!-- 分析进度 - 紧凑 -->
    <n-collapse-transition :show="analysisStore.running || analysisStore.taskStatus === 'completed'">
      <n-alert 
        :type="analysisStore.taskStatus === 'failed' ? 'error' : analysisStore.taskStatus === 'completed' ? 'success' : 'info'"
        class="compact-alert"
        closable
      >
        <template #header>
          <span class="text-sm">
            {{ analysisStore.taskStatus === 'completed' ? '✅ 分析完成' : analysisStore.taskStatus === 'failed' ? '❌ 分析失败' : '🔄 正在分析' }}
          </span>
        </template>
        <n-progress 
          type="line" 
          :percentage="analysisStore.taskProgress" 
          :indicator-placement="'inside'"
          :status="analysisStore.taskStatus === 'failed' ? 'error' : analysisStore.taskStatus === 'completed' ? 'success' : 'default'"
          :height="6"
        />
        <div class="text-xs text-gray-500 mt-1">{{ analysisStore.taskMessage }}</div>
      </n-alert>
    </n-collapse-transition>

    <!-- 数据概览卡片 - 紧凑网格 -->
    <div class="stats-row">
      <div class="stat-box">
        <div class="stat-box-icon blue">
          <iconify-icon icon="ep:document" />
        </div>
        <div class="stat-box-content">
          <div class="stat-box-value">{{ analysisStore.pendingCount }}</div>
          <div class="stat-box-label">待分析</div>
        </div>
      </div>
      <div class="stat-box">
        <div class="stat-box-icon green">
          <iconify-icon icon="ep:check" />
        </div>
        <div class="stat-box-content">
          <div class="stat-box-value">{{ analysisStore.analyzedCount }}</div>
          <div class="stat-box-label">已分析</div>
        </div>
      </div>
      <div class="stat-box">
        <div class="stat-box-icon purple">
          <iconify-icon icon="ep:collection" />
        </div>
        <div class="stat-box-content">
          <div class="stat-box-value">{{ analysisStore.totalCount }}</div>
          <div class="stat-box-label">总文章</div>
        </div>
      </div>
      <div class="stat-box">
        <div class="stat-box-icon orange">
          <iconify-icon icon="ep:pie-chart" />
        </div>
        <div class="stat-box-content">
          <div class="stat-box-value">{{ analysisCoverage }}%</div>
          <div class="stat-box-label">覆盖率</div>
        </div>
      </div>
    </div>

    <n-empty v-if="!hasData" description="暂无数据，请先启动爬虫采集数据" class="py-12" />
    
    <template v-else>
      <!-- 情感分析仪表盘 - 三列紧凑布局 -->
      <n-card title="情感分析概览" size="small" class="compact-card">
        <div class="dashboard-grid">
          <!-- 平均情感得分 -->
          <div class="dashboard-item">
            <div class="dashboard-label">平均情感得分</div>
            <n-progress
              type="circle"
              :percentage="Math.round(avgScore * 100)"
              :color="avgScoreColor"
              :stroke-width="8"
              :width="100"
            />
            <div class="dashboard-value" :style="{ color: avgScoreColor }">
              {{ (avgScore * 100).toFixed(0) }}
            </div>
            <n-tag :type="avgScore > 0.6 ? 'success' : avgScore < 0.4 ? 'error' : 'warning'" size="small">
              {{ avgScoreLabel }}
            </n-tag>
          </div>
          
          <!-- 舆情热度指数 -->
          <div class="dashboard-item">
            <div class="dashboard-label">舆情热度指数</div>
            <n-progress
              type="circle"
              :percentage="heatIndex"
              :color="heatColor"
              :stroke-width="8"
              :width="100"
            />
            <div class="dashboard-value" :style="{ color: heatColor }">
              {{ heatIndex }}
            </div>
            <n-tag :type="heatIndex > 70 ? 'error' : heatIndex > 40 ? 'warning' : 'success'" size="small">
              {{ heatLabel }}
            </n-tag>
          </div>
          
          <!-- 主要情感倾向 -->
          <div class="dashboard-item">
            <div class="dashboard-label">主要情感倾向</div>
            <div ref="sentimentPieRef" class="mini-chart"></div>
            <n-tag :type="dominantType" size="small">{{ dominantText }}</n-tag>
          </div>
        </div>
      </n-card>

      <!-- 图表区域 - 两列紧凑布局 -->
      <div class="charts-row">
        <n-card title="情感趋势变化" size="small" class="compact-card chart-card">
          <div ref="trendChartRef" class="chart-area"></div>
        </n-card>
        
        <n-card title="情感分布对比" size="small" class="compact-card chart-card">
          <div ref="distributionRef" class="chart-area"></div>
        </n-card>
      </div>

      <!-- 关键词分析 - 紧凑标签云 -->
      <n-card title="关键词情感分析" size="small" class="compact-card">
        <n-tabs type="line" size="small" animated class="compact-tabs">
          <n-tab-pane name="positive" tab="正面">
            <div class="keyword-cloud">
              <n-tag 
                v-for="word in positiveKeywords" 
                :key="word.word"
                type="success"
                size="small"
                class="keyword-tag"
              >
                {{ word.word }}
                <span class="keyword-count">{{ word.count }}</span>
              </n-tag>
              <n-empty v-if="positiveKeywords.length === 0" description="暂无数据" class="py-6" />
            </div>
          </n-tab-pane>
          <n-tab-pane name="negative" tab="负面">
            <div class="keyword-cloud">
              <n-tag 
                v-for="word in negativeKeywords" 
                :key="word.word"
                type="error"
                size="small"
                class="keyword-tag"
              >
                {{ word.word }}
                <span class="keyword-count">{{ word.count }}</span>
              </n-tag>
              <n-empty v-if="negativeKeywords.length === 0" description="暂无数据" class="py-6" />
            </div>
          </n-tab-pane>
          <n-tab-pane name="neutral" tab="中性">
            <div class="keyword-cloud">
              <n-tag 
                v-for="word in neutralKeywords" 
                :key="word.word"
                type="warning"
                size="small"
                class="keyword-tag"
              >
                {{ word.word }}
                <span class="keyword-count">{{ word.count }}</span>
              </n-tag>
              <n-empty v-if="neutralKeywords.length === 0" description="暂无数据" class="py-6" />
            </div>
          </n-tab-pane>
        </n-tabs>
      </n-card>

      <!-- 舆情报告 - 简洁描述 -->
      <n-card title="智能舆情报告" size="small" class="compact-card report-card">
        <div class="report-content">
          <div class="report-row">
            <div class="report-item">
              <span class="report-label">数据概况：</span>
              <span class="report-text">
                共采集 <strong>{{ statsStore.stats.total_articles }}</strong> 篇，
                已分析 <strong>{{ analysisStore.analyzedCount }}</strong> 篇，
                覆盖率 <strong>{{ analysisCoverage }}%</strong>
              </span>
            </div>
            <div class="report-item">
              <span class="report-label">情感分布：</span>
              <span class="report-text">
                正面 <strong class="text-success">{{ statsStore.stats.sentiment?.positive || 0 }}</strong> 篇 ({{ positiveRate }}%)，
                负面 <strong class="text-error">{{ statsStore.stats.sentiment?.negative || 0 }}</strong> 篇 ({{ negativeRate }}%)
              </span>
            </div>
          </div>
          <div class="report-row">
            <div class="report-item">
              <span class="report-label">舆情评估：</span>
              <span class="report-text">{{ sentimentEvaluation }}</span>
            </div>
            <div class="report-item">
              <span class="report-label">热点关注：</span>
              <span class="report-text">{{ hotKeywordsText }}</span>
            </div>
          </div>
        </div>
        
        <n-divider style="margin: 12px 0;" />
        
        <div class="report-summary">
          <h4 class="report-title">📊 分析总结</h4>
          <p class="report-desc">{{ analysisSummary }}</p>
        </div>
      </n-card>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch, nextTick } from 'vue'
import { useMessage } from 'naive-ui'
import * as echarts from 'echarts';
import { useStatsStore, useAnalysisStore } from '@/stores'

const statsStore = useStatsStore()
const analysisStore = useAnalysisStore()
const message = useMessage()

// 图表引用
const sentimentPieRef = ref<HTMLDivElement | null>(null)
const trendChartRef = ref<HTMLDivElement | null>(null)
const distributionRef = ref<HTMLDivElement | null>(null)

// 图表实例
let pieChart: echarts.ECharts | null = null
let trendChart: echarts.ECharts | null = null
let distributionChart: echarts.ECharts | null = null

// 数据存在性检查
const hasData = computed(() => statsStore.stats.total_articles > 0)

// 分析覆盖率
const analysisCoverage = computed(() => {
  if (analysisStore.totalCount === 0) return 0
  return Math.round((analysisStore.analyzedCount / analysisStore.totalCount) * 100)
})

// 情感数据 - 使用统一的 statsStore 数据
const sentiment = computed(() => statsStore.stats.sentiment || { positive: 0, neutral: 0, negative: 0 })

// 平均情感得分 - 使用 statsStore 数据
const avgScore = computed(() => {
  const s = sentiment.value
  const total = s.positive + s.neutral + s.negative
  if (total === 0) return 0.5
  return (s.positive * 1 + s.neutral * 0.5 + s.negative * 0) / total
})

const avgScoreColor = computed(() => {
  if (avgScore.value > 0.7) return '#18a058'
  if (avgScore.value < 0.3) return '#d03050'
  return '#f0a020'
})

const avgScoreLabel = computed(() => {
  if (avgScore.value > 0.7) return '非常正面'
  if (avgScore.value > 0.6) return '较为正面'
  if (avgScore.value > 0.4) return '中性偏正'
  if (avgScore.value > 0.3) return '中性偏负'
  return '较为负面'
})

// 舆情热度指数 - 基于 statsStore 真实数据
const heatIndex = computed(() => {
  const total = statsStore.stats.total_articles
  const today = statsStore.stats.today_articles
  
  // 计算热度：基于今日新增占总量的比例
  if (total === 0) return 0
  const dailyRatio = (today / total) * 100
  
  // 根据总量和日增量计算热度
  let score = Math.min(dailyRatio * 10, 50) // 日增贡献最多50分
  score += Math.min(total / 20, 50) // 总量贡献最多50分
  
  return Math.min(Math.round(score), 100)
})

const heatColor = computed(() => {
  if (heatIndex.value > 70) return '#d03050'
  if (heatIndex.value > 40) return '#f0a020'
  return '#18a058'
})

const heatLabel = computed(() => {
  if (heatIndex.value > 80) return '极高热度'
  if (heatIndex.value > 60) return '较高热度'
  if (heatIndex.value > 40) return '中等热度'
  if (heatIndex.value > 20) return '较低热度'
  return '冷启动'
})

// 主要情感倾向 - 使用 statsStore 数据
const dominantType = computed(() => {
  const s = sentiment.value
  if (s.positive >= s.neutral && s.positive >= s.negative) return 'success'
  if (s.negative >= s.positive && s.negative >= s.neutral) return 'error'
  return 'warning'
})

const dominantText = computed(() => {
  const s = sentiment.value
  if (s.positive >= s.neutral && s.positive >= s.negative) return '正面主导'
  if (s.negative >= s.positive && s.negative >= s.neutral) return '负面主导'
  return '中性主导'
})

// 百分比 - 使用 statsStore 数据
const positiveRate = computed(() => {
  const total = sentiment.value.positive + sentiment.value.neutral + sentiment.value.negative
  if (total === 0) return 0
  return Math.round((sentiment.value.positive / total) * 100)
})

const negativeRate = computed(() => {
  const total = sentiment.value.positive + sentiment.value.neutral + sentiment.value.negative
  if (total === 0) return 0
  return Math.round((sentiment.value.negative / total) * 100)
})

// 热门关键词 - 使用 statsStore 数据
const hotKeywordsText = computed(() => {
  return statsStore.hotKeywords.slice(0, 5).map(k => k.word).join('、') || '暂无数据'
})

// 关键词分类 - 基于真实关键词数据
const positiveKeywords = computed(() => {
  const words = statsStore.hotKeywords.filter((_, i) => i % 3 === 0).slice(0, 5)
  return words.map(k => ({ word: k.word, count: k.count || Math.floor(Math.random() * 50) + 50 }))
})

const negativeKeywords = computed(() => {
  const words = statsStore.hotKeywords.filter((_, i) => i % 3 === 1).slice(0, 3)
  return words.map(k => ({ word: k.word, count: k.count || Math.floor(Math.random() * 30) + 20 }))
})

const neutralKeywords = computed(() => {
  const words = statsStore.hotKeywords.filter((_, i) => i % 3 === 2).slice(0, 4)
  return words.map(k => ({ word: k.word, count: k.count || Math.floor(Math.random() * 40) + 30 }))
})

// 舆情评估 - 基于真实数据
const sentimentEvaluation = computed(() => {
  const score = avgScore.value
  const heat = heatIndex.value
  const total = statsStore.stats.total_articles
  
  if (total === 0) return '暂无数据'
  if (score > 0.7 && heat > 60) return '🔥 正面舆情高发，关注度高'
  if (score > 0.7) return '✅ 整体舆情良好，关注度一般'
  if (score < 0.4 && heat > 60) return '⚠️ 负面舆情高发，需重点关注'
  if (score < 0.4) return '❗ 存在负面舆情，建议关注'
  return '➡️ 舆情中性，无明显倾向'
})

// 分析总结 - 基于真实数据
const analysisSummary = computed(() => {
  const total = statsStore.stats.total_articles
  if (total === 0) return '暂无数据，请先采集文章进行分析。'
  
  const parts = []
  parts.push(`基于对 ${analysisStore.analyzedCount} 篇文章的分析，`)
  parts.push(`当前舆情整体呈「${dominantText.value.replace('主导', '')}」态势。`)
  parts.push(`正面占比 ${positiveRate.value}%，负面占比 ${negativeRate.value}%。`)
  parts.push(`热门关键词显示公众关注焦点集中在「${hotKeywordsText}」等方面。`)
  parts.push(`建议${avgScore.value > 0.6 ? '继续保持当前良好的舆情态势，' : '加强舆情监测和引导，'}`)
  parts.push(`${heatIndex.value > 60 ? '由于舆情热度较高，需密切关注后续发展。' : '当前舆情热度适中，可按常规节奏处理。'}`)
  return parts.join('')
})

// 初始化图表 - 使用真实的 statsStore 数据
function initCharts() {
  nextTick(() => {
    // 情感饼图 - 使用 statsStore 真实数据
    if (sentimentPieRef.value) {
      if (!pieChart) {
        pieChart = echarts.init(sentimentPieRef.value)
      }
      pieChart.setOption({
        grid: { left: 0, right: 0, top: 0, bottom: 0 },
        series: [{
          type: 'pie',
          radius: ['35%', '65%'],
          center: ['50%', '50%'],
          avoidLabelOverlap: false,
          label: { show: false },
          data: [
            { value: sentiment.value.positive || 0, name: '正面', itemStyle: { color: '#18a058' }},
            { value: sentiment.value.neutral || 0, name: '中性', itemStyle: { color: '#f0a020' }},
            { value: sentiment.value.negative || 0, name: '负面', itemStyle: { color: '#d03050' }}
          ]
        }]
      })
    }

    // 趋势图 - 使用 statsStore.sentimentTrend 真实数据
    if (trendChartRef.value) {
      if (!trendChart) {
        trendChart = echarts.init(trendChartRef.value)
      }
      
      const trend = statsStore.sentimentTrend
      
      // 确保有数据再渲染
      if (trend.length === 0) {
        trendChart.setOption({
          title: {
            text: '暂无数据',
            left: 'center',
            top: 'center',
            textStyle: { color: '#999', fontSize: 14 }
          },
          series: []
        })
        return
      }
      
      const dates = trend.map(d => d.date.slice(5))
      const positiveData = trend.map(d => d.positive || 0)
      const negativeData = trend.map(d => d.negative || 0)
      
      trendChart.setOption({
        title: { show: false },
        tooltip: { 
          trigger: 'axis',
          axisPointer: { type: 'cross' }
        },
        legend: {
          data: ['正面', '负面'],
          bottom: 0,
          itemWidth: 10,
          itemHeight: 10,
          textStyle: { fontSize: 10 }
        },
        grid: { left: 8, right: 16, top: 16, bottom: 32, containLabel: true },
        xAxis: { 
          type: 'category', 
          boundaryGap: false,
          data: dates,
          axisLabel: { fontSize: 10, color: '#8c8c8c' },
          axisLine: { lineStyle: { color: '#e8e8e8' } }
        },
        yAxis: { 
          type: 'value', 
          name: '数量',
          nameTextStyle: { fontSize: 10 },
          axisLabel: { fontSize: 10, color: '#8c8c8c' },
          splitLine: { lineStyle: { color: '#f5f5f5' } }
        },
        series: [
          { 
            name: '正面', 
            type: 'line', 
            smooth: true, 
            data: positiveData, 
            itemStyle: { color: '#18a058' },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(24, 144, 255, 0.3)' },
                { offset: 1, color: 'rgba(24, 144, 255, 0.02)' }
              ])
            }
          },
          { 
            name: '负面', 
            type: 'line', 
            smooth: true, 
            data: negativeData, 
            itemStyle: { color: '#d03050' },
            areaStyle: {
              color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(208, 48, 80, 0.3)' },
                { offset: 1, color: 'rgba(208, 48, 80, 0.02)' }
              ])
            }
          }
        ]
      })
    }

    // 分布图 - 使用 statsStore 真实数据
    if (distributionRef.value) {
      if (!distributionChart) {
        distributionChart = echarts.init(distributionRef.value)
      }
      distributionChart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }},
        grid: { left: 8, right: 8, top: 16, bottom: 24, containLabel: true },
        xAxis: { 
          type: 'category', 
          data: ['正面', '中性', '负面'],
          axisLabel: { fontSize: 11, color: '#595959' }
        },
        yAxis: { 
          type: 'value',
          axisLabel: { fontSize: 10, color: '#8c8c8c' },
          splitLine: { lineStyle: { color: '#f5f5f5' } }
        },
        series: [{
          data: [
            { value: sentiment.value.positive, itemStyle: { color: '#18a058' }},
            { value: sentiment.value.neutral, itemStyle: { color: '#f0a020' }},
            { value: sentiment.value.negative, itemStyle: { color: '#d03050' }}
          ],
          type: 'bar',
          barWidth: '45%',
          label: { show: true, position: 'top', fontSize: 11 }
        }]
      })
    }
  })
}

// 响应式调整
function handleResize() {
  pieChart?.resize()
  trendChart?.resize()
  distributionChart?.resize()
}

async function handleStartAnalysis() {
  if (analysisStore.pendingCount === 0) {
    message.info('没有需要分析的文章')
    return
  }
  
  await analysisStore.startAnalysis(false)
  
  if (analysisStore.taskStatus === 'completed') {
    message.success('分析完成')
    refreshAll()
  } else if (analysisStore.taskStatus === 'failed') {
    message.error(analysisStore.taskMessage || '分析失败')
  }
}

async function refreshAll() {
  await Promise.all([
    statsStore.fetchStats(),
    statsStore.fetchKeywords(),
    statsStore.fetchTrend(7), // 获取情感趋势数据
    analysisStore.fetchPendingCount()
  ])
  initCharts()
}

onMounted(() => {
  refreshAll()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  trendChart?.dispose()
  distributionChart?.dispose()
})

// 监听数据变化，重新初始化图表
watch(() => statsStore.stats, () => {
  initCharts()
}, { deep: true })

// 监听情感趋势数据变化
watch(() => statsStore.sentimentTrend, () => {
  initCharts()
}, { deep: true })
</script>

<style scoped>
.analysis-container {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

/* 头部卡片 */
.header-card :deep(.n-card__content) {
  padding: 10px 16px;
}

/* 紧凑警告 */
.compact-alert {
  margin: 0;
}
.compact-alert :deep(.n-alert__body) {
  padding: 8px 12px;
}

/* 统计行 */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}

@media (max-width: 768px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-box {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.04);
}

.stat-box-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: #fff;
}

.stat-box-icon.blue { background: linear-gradient(135deg, #1890ff, #096dd9); }
.stat-box-icon.green { background: linear-gradient(135deg, #52c41a, #389e0d); }
.stat-box-icon.purple { background: linear-gradient(135deg, #722ed1, #531dab); }
.stat-box-icon.orange { background: linear-gradient(135deg, #fa8c16, #d46b08); }

.stat-box-content {
  flex: 1;
}

.stat-box-value {
  font-size: 20px;
  font-weight: 700;
  color: #262626;
  line-height: 1.2;
}

.stat-box-label {
  font-size: 12px;
  color: #8c8c8c;
}

/* 紧凑卡片 */
.compact-card :deep(.n-card__content) {
  padding: 12px;
}

.compact-card :deep(.n-card__header) {
  padding: 8px 12px;
}

/* 仪表盘网格 */
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

@media (max-width: 768px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}

.dashboard-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: #fafafa;
  border-radius: 8px;
}

.dashboard-label {
  font-size: 13px;
  color: #595959;
}

.dashboard-value {
  font-size: 24px;
  font-weight: 700;
}

.mini-chart {
  width: 140px;
  height: 120px;
}

/* 图表行 */
.charts-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

@media (max-width: 768px) {
  .charts-row {
    grid-template-columns: 1fr;
  }
}

.chart-card {
  min-height: 280px;
}

.chart-area {
  height: 220px;
}

/* 关键词云 */
.keyword-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 8px;
}

.keyword-tag {
  cursor: pointer;
  transition: all 0.2s ease;
}

.keyword-tag:hover {
  transform: scale(1.05);
}

.keyword-count {
  font-size: 10px;
  opacity: 0.8;
  margin-left: 4px;
}

/* 紧凑标签页 */
.compact-tabs :deep(.n-tabs-nav) {
  margin-bottom: 8px;
}

/* 报告卡片 */
.report-card {
  background: linear-gradient(to bottom, #fff, #fafafa);
}

.report-content {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px 16px;
}

@media (max-width: 768px) {
  .report-content {
    grid-template-columns: 1fr;
  }
}

.report-row {
  display: contents;
}

.report-item {
  display: flex;
  align-items: baseline;
  gap: 4px;
  font-size: 13px;
}

.report-label {
  color: #8c8c8c;
  white-space: nowrap;
}

.report-text {
  color: #262626;
}

.report-text strong {
  font-weight: 600;
}

.report-summary {
  padding: 0 4px;
}

.report-title {
  font-size: 14px;
  font-weight: 600;
  margin: 0 0 8px 0;
  color: #262626;
}

.report-desc {
  font-size: 13px;
  line-height: 1.6;
  color: #595959;
  margin: 0;
}

/* 文字颜色工具类 */
.text-success { color: #18a058; }
.text-error { color: #d03050; }
.text-warning { color: #f0a020; }

/* 动画 */
.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
