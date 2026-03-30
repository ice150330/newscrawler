<template>
  <div class="analysis-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>舆情分析</span>
              <el-radio-group v-model="timeRange" size="small">
                <el-radio-button label="7">近7天</el-radio-button>
                <el-radio-button label="30">近30天</el-radio-button>
                <el-radio-button label="90">近90天</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          
          <el-empty v-if="!hasData" description="暂无数据，请先启动爬虫采集数据" />
          
          <div v-else>
            <el-row :gutter="20" class="mb-4">
              <el-col :xs="24" :md="8">
                <div class="stat-box">
                  <div class="stat-label">平均情感得分</div>
                  <div class="stat-value" :class="avgScoreClass">
                    {{ avgScore.toFixed(2) }}
                  </div>
                </div>
              </el-col>
              <el-col :xs="24" :md="8">
                <div class="stat-box">
                  <div class="stat-label">舆情热度</div>
                  <div class="stat-value">{{ heatLevel }}</div>
                </div>
              </el-col>
              <el-col :xs="24" :md="8">
                <div class="stat-box">
                  <div class="stat-label">主要情感倾向</div>
                  <div class="stat-value" :class="dominantClass">
                    {{ dominantSentiment }}
                  </div>
                </div>
              </el-col>
            </el-row>
            
            <el-divider />
            
            <h4>分析报告</h4>
            <div class="analysis-report">
              <p>基于最近 {{ timeRange }} 天的数据分析：</p>
              <ul>
                <li>共采集文章 {{ statsStore.stats.totalArticles }} 篇</li>
                <li>正面文章占比 {{ statsStore.positiveRate }}%</li>
                <li>热门关键词包括：{{ hotKeywordsText }}</li>
              </ul>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useStatsStore } from '@/stores/stats'

const statsStore = useStatsStore()
const timeRange = ref(7)
const hasData = computed(() => statsStore.stats.totalArticles > 0)

// 平均情感得分
const avgScore = computed(() => {
  return statsStore.stats.sentiment?.avg || 0.5
})

// 平均得分样式
const avgScoreClass = computed(() => {
  if (avgScore.value > 0.6) return 'positive'
  if (avgScore.value < 0.4) return 'negative'
  return 'neutral'
})

// 热度等级
const heatLevel = computed(() => {
  const count = statsStore.stats.totalArticles
  if (count > 1000) return '🔥🔥🔥 极高'
  if (count > 500) return '🔥🔥 高'
  if (count > 100) return '🔥 中等'
  return '📊 较低'
})

// 主要情感倾向
const dominantSentiment = computed(() => {
  const sentiment = statsStore.stats.sentiment
  if (!sentiment) return '未知'
  
  const max = Math.max(
    sentiment.positive || 0,
    sentiment.negative || 0,
    sentiment.neutral || 0
  )
  
  if (max === sentiment.positive) return '正面'
  if (max === sentiment.negative) return '负面'
  return '中性'
})

// 情感倾向样式
const dominantClass = computed(() => {
  const map = { '正面': 'positive', '负面': 'negative', '中性': 'neutral' }
  return map[dominantSentiment.value] || ''
})

// 热门关键词文本
const hotKeywordsText = computed(() => {
  return statsStore.hotKeywords
    .slice(0, 5)
    .map(k => k.word)
    .join('、') || '暂无数据'
})

// 监听时间范围变化
watch(timeRange, () => {
  statsStore.fetchSentimentTrend(timeRange.value)
  statsStore.fetchHotKeywords(timeRange.value)
})

onMounted(() => {
  statsStore.fetchStats()
  statsStore.fetchSentimentTrend(timeRange.value)
  statsStore.fetchHotKeywords(timeRange.value)
})
</script>

<style scoped lang="scss">
.analysis-page {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .stat-box {
    text-align: center;
    padding: 30px;
    background: #f5f7fa;
    border-radius: 8px;
    
    .stat-label {
      color: #666;
      margin-bottom: 10px;
    }
    
    .stat-value {
      font-size: 36px;
      font-weight: bold;
      
      &.positive {
        color: #67c23a;
      }
      
      &.negative {
        color: #f56c6c;
      }
      
      &.neutral {
        color: #909399;
      }
    }
  }
  
  .mb-4 {
    margin-bottom: 20px;
  }
  
  .analysis-report {
    line-height: 2;
    color: #333;
    
    ul {
      margin-top: 10px;
      padding-left: 20px;
    }
  }
}
</style>
