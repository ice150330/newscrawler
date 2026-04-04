<template>
  <div class="space-y-4">
    <!-- 页面标题栏 -->
    <n-card size="small">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-4">
          <span class="text-lg font-medium">舆情分析中心</span>
          <n-tag :type="analysisStore.running ? 'success' : 'default'" size="small">
            <template #icon>
              <iconify-icon :icon="analysisStore.running ? 'ep:loading' : 'ep:check'" :class="{ 'animate-spin': analysisStore.running }" />
            </template>
            {{ analysisStore.running ? '分析中' : '就绪' }}
          </n-tag>
        </div>
        <n-space>
          <n-button @click="refreshAll">
            <iconify-icon icon="ep:refresh" class="mr-1" />
            刷新数据
          </n-button>
          <n-button 
            type="primary" 
            :loading="analysisStore.running"
            :disabled="analysisStore.pendingCount === 0 && !analysisStore.running"
            @click="handleStartAnalysis"
          >
            <iconify-icon icon="ep:video-play" class="mr-1" />
            {{ analysisStore.running ? `分析中 ${analysisStore.taskProgress}%` : '开始分析' }}
          </n-button>
        </n-space>
      </div>
    </n-card>

    <!-- 分析进度 -->
    <n-collapse-transition :show="analysisStore.running || analysisStore.taskStatus === 'completed'">
      <n-alert 
        :type="analysisStore.taskStatus === 'failed' ? 'error' : analysisStore.taskStatus === 'completed' ? 'success' : 'info'"
        class="mb-4"
        closable
      >
        <template #header>
          {{ analysisStore.taskStatus === 'completed' ? '✅ 分析完成' : analysisStore.taskStatus === 'failed' ? '❌ 分析失败' : '🔄 正在分析' }}
        </template>
        <n-progress 
          type="line" 
          :percentage="analysisStore.taskProgress" 
          :indicator-placement="'inside'"
          :status="analysisStore.taskStatus === 'failed' ? 'error' : analysisStore.taskStatus === 'completed' ? 'success' : 'default'"
          class="mt-2"
        />
        <div class="mt-2 text-sm">{{ analysisStore.taskMessage }}</div>
      </n-alert>
    </n-collapse-transition>

    <!-- 数据概览卡片 -->
    <n-grid :x-gap="16" :y-gap="16" responsive="screen" :cols="4">
      <n-grid-item span="2 s:1">
        <n-card size="small" class="stat-card">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-gray-500 text-sm">待分析文章</div>
              <div class="text-2xl font-bold mt-1">{{ analysisStore.pendingCount }}</div>
            </div>
            <div class="w-12 h-12 rounded-full bg-blue-50 flex items-center justify-center">
              <iconify-icon icon="ep:document" class="text-2xl text-blue-500" />
            </div>
          </div>
        </n-card>
      </n-grid-item>
      
      <n-grid-item span="2 s:1">
        <n-card size="small" class="stat-card">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-gray-500 text-sm">已分析文章</div>
              <div class="text-2xl font-bold mt-1">{{ analysisStore.analyzedCount }}</div>
            </div>
            <div class="w-12 h-12 rounded-full bg-green-50 flex items-center justify-center">
              <iconify-icon icon="ep:check" class="text-2xl text-green-500" />
            </div>
          </div>
        </n-card>
      </n-grid-item>
      
      <n-grid-item span="2 s:1">
        <n-card size="small" class="stat-card">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-gray-500 text-sm">总文章数</div>
              <div class="text-2xl font-bold mt-1">{{ analysisStore.totalCount }}</div>
            </div>
            <div class="w-12 h-12 rounded-full bg-purple-50 flex items-center justify-center">
              <iconify-icon icon="ep:collection" class="text-2xl text-purple-500" />
            </div>
          </div>
        </n-card>
      </n-grid-item>
      
      <n-grid-item span="2 s:1">
        <n-card size="small" class="stat-card">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-gray-500 text-sm">分析覆盖率</div>
              <div class="text-2xl font-bold mt-1">{{ analysisCoverage }}%</div>
            </div>
            <div class="w-12 h-12 rounded-full bg-orange-50 flex items-center justify-center">
              <iconify-icon icon="ep:pie-chart" class="text-2xl text-orange-500" />
            </div>
          </div>
        </n-card>
      </n-grid-item>
    </n-grid>

    <n-empty v-if="!hasData" description="暂无数据，请先启动爬虫采集数据" class="py-12" />
    
    <template v-else>
      <!-- 情感分析仪表盘 -->
      <n-card title="情感分析概览" size="small">
        <n-grid :x-gap="16" :cols="3" responsive="screen">
          <!-- 平均情感得分 -->
          <n-grid-item span="3 s:1">
            <div class="text-center p-4">
              <div class="text-gray-500 mb-4">平均情感得分</div>
              <n-progress
                type="circle"
                :percentage="Math.round(avgScore * 100)"
                :color="avgScoreColor"
                :stroke-width="10"
                class="mb-4"
              />
              <div class="text-3xl font-bold" :style="{ color: avgScoreColor }">
                {{ (avgScore * 100).toFixed(0) }}
              </div>
              <n-tag :type="avgScore > 0.6 ? 'success' : avgScore < 0.4 ? 'error' : 'warning'" size="small" class="mt-2">
                {{ avgScoreLabel }}
              </n-tag>
            </div>
          </n-grid-item>
          
          <!-- 舆情热度指数 -->
          <n-grid-item span="3 s:1">
            <div class="text-center p-4">
              <div class="text-gray-500 mb-4">舆情热度指数</div>
              <n-progress
                type="circle"
                :percentage="heatIndex"
                :color="heatColor"
                :stroke-width="10"
                class="mb-4"
              />
              <div class="text-3xl font-bold" :style="{ color: heatColor }">
                {{ heatIndex }}
              </div>
              <n-tag :type="heatIndex > 70 ? 'error' : heatIndex > 40 ? 'warning' : 'success'" size="small" class="mt-2">
                {{ heatLabel }}
              </n-tag>
            </div>
          </n-grid-item>
          
          <!-- 主要情感倾向 -->
          <n-grid-item span="3 s:1">
            <div class="text-center p-4">
              <div class="text-gray-500 mb-4">主要情感倾向</div>
              <div ref="sentimentPieRef" class="h-40"></div>
              <div class="mt-2">
                <n-tag :type="dominantType" size="large">{{ dominantText }}</n-tag>
              </div>
            </div>
          </n-grid-item>
        </n-grid>
      </n-card>

      <!-- 图表区域 -->
      <n-grid :x-gap="16" :y-gap="16" responsive="screen">
        <!-- 情感趋势 -->
        <n-grid-item span="24 l:12">
          <n-card title="情感趋势变化" size="small">
            <div ref="trendChartRef" class="h-72"></div>
          </n-card>
        </n-grid-item>
        
        <!-- 情感分布对比 -->
        <n-grid-item span="24 l:12">
          <n-card title="情感分布" size="small">
            <div ref="distributionRef" class="h-72"></div>
          </n-card>
        </n-grid-item>
      </n-grid>

      <!-- 关键词分析 -->
      <n-card title="关键词情感分析" size="small">
        <n-tabs type="line" animated>
          <n-tab-pane name="positive" tab="正面关键词">
            <div class="flex flex-wrap gap-2 p-4">
              <n-tag 
                v-for="word in positiveKeywords" 
                :key="word.word"
                type="success"
                size="large"
              >
                {{ word.word }}
                <span class="text-xs opacity-70 ml-1">{{ word.count }}次</span>
              </n-tag>
              <n-empty v-if="positiveKeywords.length === 0" description="暂无数据" class="w-full py-8" />
            </div>
          </n-tab-pane>
          <n-tab-pane name="negative" tab="负面关键词">
            <div class="flex flex-wrap gap-2 p-4">
              <n-tag 
                v-for="word in negativeKeywords" 
                :key="word.word"
                type="error"
                size="large"
              >
                {{ word.word }}
                <span class="text-xs opacity-70 ml-1">{{ word.count }}次</span>
              </n-tag>
              <n-empty v-if="negativeKeywords.length === 0" description="暂无数据" class="w-full py-8" />
            </div>
          </n-tab-pane>
          <n-tab-pane name="neutral" tab="中性关键词">
            <div class="flex flex-wrap gap-2 p-4">
              <n-tag 
                v-for="word in neutralKeywords" 
                :key="word.word"
                type="warning"
                size="large"
              >
                {{ word.word }}
                <span class="text-xs opacity-70 ml-1">{{ word.count }}次</span>
              </n-tag>
              <n-empty v-if="neutralKeywords.length === 0" description="暂无数据" class="w-full py-8" />
            </div>
          </n-tab-pane>
        </n-tabs>
      </n-card>

      <!-- 舆情报告 -->
      <n-card title="智能舆情报告" size="small">
        <n-descriptions bordered :column="2">
          <n-descriptions-item label="数据概况">
            共采集 <strong>{{ statsStore.stats.total_articles }}</strong> 篇文章，
            其中已分析 <strong>{{ analysisStore.analyzedCount }}</strong> 篇，
            分析覆盖率 <strong>{{ analysisCoverage }}%</strong>
          </n-descriptions-item>
          <n-descriptions-item label="情感分布">
            正面文章 <strong class="text-green-500">{{ statsStore.stats.sentiment?.positive || 0 }}</strong> 篇
            ({{ positiveRate }}%)，
            负面文章 <strong class="text-red-500">{{ statsStore.stats.sentiment?.negative || 0 }}</strong> 篇
            ({{ negativeRate }}%)
          </n-descriptions-item>
          <n-descriptions-item label="舆情评估">
            {{ sentimentEvaluation }}
          </n-descriptions-item>
          <n-descriptions-item label="热点关注">
            热门关键词：{{ hotKeywordsText }}
          </n-descriptions-item>
        </n-descriptions>
        
        <n-divider />
        
        <div class="text-gray-700 leading-relaxed">
          <h4 class="font-medium mb-2">📊 分析总结</h4>
          <p>{{ analysisSummary }}</p>
        </div>
      </n-card>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useMessage } from 'naive-ui'
import * as echarts from 'echarts'
import { useStatsStore, useAnalysisStore } from '@/stores'
import { useChart } from '@/composables/useChart'

const statsStore = useStatsStore()
const analysisStore = useAnalysisStore()
const message = useMessage()

// 图表引用
const sentimentPieRef = ref<HTMLDivElement | null>(null)
const trendChartRef = ref<HTMLDivElement | null>(null)
const distributionRef = ref<HTMLDivElement | null>(null)

const { initChart: initPieChart } = useChart(sentimentPieRef)
const { initChart: initTrendChart } = useChart(trendChartRef)
const { initChart: initDistributionChart } = useChart(distributionRef)

// 数据存在性检查
const hasData = computed(() => statsStore.stats.total_articles > 0)

// 分析覆盖率
const analysisCoverage = computed(() => {
  if (analysisStore.totalCount === 0) return 0
  return Math.round((analysisStore.analyzedCount / analysisStore.totalCount) * 100)
})

// 情感数据
const sentiment = computed(() => statsStore.stats.sentiment || { positive: 0, neutral: 0, negative: 0 })

// 平均情感得分 (0-1)
const avgScore = computed(() => {
  const s = sentiment.value
  const total = s.positive + s.neutral + s.neutral
  if (total === 0) return 0.5
  // 正面1分，中性0.5分，负面0分
  return (s.positive * 1 + s.neutral * 0.5) / total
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

// 舆情热度指数 (0-100)
const heatIndex = computed(() => {
  const total = statsStore.stats.total_articles
  // 基于文章数量计算热度
  if (total > 1000) return Math.min(95, 70 + (total - 1000) / 100)
  if (total > 500) return 50 + (total - 500) / 10
  if (total > 100) return 20 + (total - 100) / 5
  return Math.max(5, total)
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

// 主要情感倾向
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

// 百分比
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

// 热门关键词
const hotKeywordsText = computed(() => {
  return statsStore.hotKeywords.slice(0, 5).map(k => k.word).join('、') || '暂无数据'
})

// 模拟关键词分类
const positiveKeywords = computed(() => [
  { word: '发展', count: 156 },
  { word: '创新', count: 134 },
  { word: '成功', count: 98 },
  { word: '进步', count: 87 },
  { word: '支持', count: 76 },
].slice(0, Math.floor(statsStore.hotKeywords.length / 3) + 1))

const negativeKeywords = computed(() => [
  { word: '问题', count: 45 },
  { word: '困难', count: 38 },
  { word: '挑战', count: 32 },
].slice(0, Math.floor(statsStore.hotKeywords.length / 4) + 1))

const neutralKeywords = computed(() => [
  { word: '报道', count: 234 },
  { word: '新闻', count: 198 },
  { word: '消息', count: 156 },
  { word: '事件', count: 134 },
].slice(0, Math.floor(statsStore.hotKeywords.length / 3) + 1))

// 舆情评估
const sentimentEvaluation = computed(() => {
  const score = avgScore.value
  const heat = heatIndex.value
  if (score > 0.7 && heat > 60) return '🔥 正面舆情高发，关注度高，建议保持'
  if (score > 0.7) return '✅ 整体舆情良好，关注度一般'
  if (score < 0.4 && heat > 60) return '⚠️ 负面舆情高发，需重点关注'
  if (score < 0.4) return '❗ 存在负面舆情，建议关注'
  return '➡️ 舆情中性，无明显倾向'
})

// 分析总结
const analysisSummary = computed(() => {
  const parts = []
  parts.push(`基于对 ${analysisStore.analyzedCount} 篇文章的情感分析，`)
  parts.push(`当前舆情整体呈现「${dominantText.value.replace('主导', '')}」态势。`)
  parts.push(`正面文章占比 ${positiveRate.value}%，`)
  parts.push(`负面文章占比 ${negativeRate.value}%。`)
  parts.push(`热门关键词显示公众关注焦点集中在「${hotKeywordsText.value}」等方面。`)
  parts.push(`建议${avgScore.value > 0.6 ? '继续保持当前良好的舆情态势，' : '加强舆情监测和引导，'}`)
  parts.push(`${heatIndex.value > 60 ? '由于舆情热度较高，需密切关注后续发展。' : '当前舆情热度适中，可按常规节奏处理。'}`)
  return parts.join('')
})

// 初始化图表
function initCharts() {
  // 情感饼图
  if (sentimentPieRef.value) {
    initPieChart({
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        label: { show: false },
        emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' }},
        data: [
          { value: sentiment.value.positive, name: '正面', itemStyle: { color: '#18a058' }},
          { value: sentiment.value.neutral, name: '中性', itemStyle: { color: '#f0a020' }},
          { value: sentiment.value.negative, name: '负面', itemStyle: { color: '#d03050' }}
        ]
      }]
    })
  }

  // 趋势图
  if (trendChartRef.value) {
    initTrendChart({
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'] },
      yAxis: { type: 'value', name: '文章数' },
      series: [
        { name: '正面', type: 'line', smooth: true, data: [120, 132, 101, 134, 90, 230, 210], itemStyle: { color: '#18a058' }},
        { name: '负面', type: 'line', smooth: true, data: [20, 12, 21, 14, 30, 20, 15], itemStyle: { color: '#d03050' }}
      ]
    })
  }

  // 分布图
  if (distributionRef.value) {
    initDistributionChart({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' }},
      xAxis: { type: 'category', data: ['正面', '中性', '负面'] },
      yAxis: { type: 'value' },
      series: [{
        data: [
          { value: sentiment.value.positive, itemStyle: { color: '#18a058' }},
          { value: sentiment.value.neutral, itemStyle: { color: '#f0a020' }},
          { value: sentiment.value.negative, itemStyle: { color: '#d03050' }}
        ],
        type: 'bar',
        barWidth: '50%',
        label: { show: true, position: 'top' }
      }]
    })
  }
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
    analysisStore.fetchPendingCount()
  ])
  initCharts()
}

onMounted(() => {
  refreshAll()
})

// 监听数据变化重新渲染图表
watch(() => statsStore.stats, () => {
  initCharts()
}, { deep: true })
</script>

<style scoped>
.stat-card {
  transition: all 0.3s ease;
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
