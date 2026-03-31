<template>
  <n-card title="舆情分析">
    <n-empty v-if="!hasData" description="暂无数据，请先启动爬虫采集数据" class="py-12" />
    
    <template v-else>
      <!-- 仪表盘卡片 -->
      <n-grid :x-gap="16" :cols="3" responsive="screen">
        <n-grid-item span="3 s:1">
          <n-card class="text-center">
            <div class="text-gray-500 mb-4">平均情感得分</div>
            <n-progress
              type="circle"
              :percentage="Math.round(avgScore * 100)"
              :color="avgScore > 0.6 ? '#18a058' : avgScore < 0.4 ? '#d03050' : '#f0a020'"
            />
            <div class="mt-4 text-2xl font-bold" :class="avgScoreClass">
              {{ (avgScore * 100).toFixed(0) }}%
            </div>
          </n-card>
        </n-grid-item>
        <n-grid-item span="3 s:1">
          <n-card class="text-center">
            <div class="text-gray-500 mb-4">舆情热度</div>
            <n-progress
              type="circle"
              :percentage="heatLevel.level * 33 + 1"
              :color="heatLevel.level >= 2 ? '#d03050' : heatLevel.level >= 1 ? '#f0a020' : '#18a058'"
            />
            <div class="mt-4 text-2xl font-bold text-blue-600">
              {{ heatLevel.label }}
            </div>
          </n-card>
        </n-grid-item>
        <n-grid-item span="3 s:1">
          <n-card class="text-center">
            <div class="text-gray-500 mb-4">主要情感倾向</div>
            <n-progress
              type="circle"
              :percentage="positiveRate"
              :color="dominantSentiment === 'positive' ? '#18a058' : dominantSentiment === 'negative' ? '#d03050' : '#f0a020'"
            />
            <div class="mt-4 text-2xl font-bold" :class="dominantClass">
              {{ dominantSentimentText }}
            </div>
          </n-card>
        </n-grid-item>
      </n-grid>

      <n-divider />

      <!-- 情感趋势图 -->
      <n-card title="情感趋势" class="mb-4">
        <div ref="sentimentTrendRef" class="h-72" />
      </n-card>

      <n-divider />

      <!-- 分析报告 -->
      <h4 class="font-medium mb-4">分析报告</h4>
      <div class="text-gray-700 leading-relaxed">
        <p>基于最近的数据分析：</p>
        <ul class="list-disc list-inside mt-2 space-y-1">
          <li>共采集文章 {{ statsStore.stats.totalArticles }} 篇</li>
          <li>正面文章占比 {{ positiveRate }}%</li>
          <li>热门关键词包括：{{ hotKeywordsText }}</li>
        </ul>
      </div>
    </template>
  </n-card>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, toRef } from 'vue'
import { useStatsStore } from '@/stores'
import { useSentimentAnalysis } from '@/composables/useSentimentAnalysis'
import { useChart } from '@/composables/useChart'

const statsStore = useStatsStore()

// 使用组合式函数
const { 
  avgScore, 
  dominantSentiment, 
  dominantSentimentText,
  heatLevel, 
  positiveRate, 
  sentimentDistribution,
  dominantClass,
  avgScoreClass
} = useSentimentAnalysis(toRef(statsStore, 'stats'))

// 数据存在性检查
const hasData = computed(() => statsStore.stats.totalArticles > 0)

// 热门关键词文本
const hotKeywordsText = computed(() => {
  return statsStore.hotKeywords.slice(0, 5).map(k => k.word).join('、') || '暂无数据'
})

// 情感趋势图
const sentimentTrendRef = ref<HTMLDivElement | null>(null)
const { initChart: initSentimentTrend } = useChart(sentimentTrendRef)

function initSentimentTrendChart() {
  const s = sentimentDistribution.value
  initSentimentTrend({
    tooltip: { 
      trigger: 'axis',
      formatter: '{b}: {c} 篇文章'
    },
    xAxis: { 
      type: 'category', 
      data: ['正面', '中性', '负面'],
      axisLabel: {
        fontSize: 14
      }
    },
    yAxis: { 
      type: 'value',
      name: '文章数量',
      minInterval: 1
    },
    series: [{
      data: [
        { value: s.positive, itemStyle: { color: '#18a058' } },
        { value: s.neutral, itemStyle: { color: '#f0a020' } },
        { value: s.negative, itemStyle: { color: '#d03050' } }
      ],
      type: 'line',
      smooth: true,
      lineStyle: { width: 3 },
      areaStyle: {
        opacity: 0.1
      }
    }],
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    }
  })
}

onMounted(() => {
  statsStore.fetchStats()
  statsStore.fetchKeywords()
  
  // 延迟初始化图表，确保 DOM 已渲染
  setTimeout(() => {
    initSentimentTrendChart()
  }, 100)
})
</script>
