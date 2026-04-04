import { computed } from 'vue'
import type { Ref } from 'vue'
import type { StatsData } from '@/typings/api'

/**
 * 舆情分析组合式函数
 * 封装与舆情情感相关的计算逻辑
 * @param stats - StatsData 的响应式引用
 * @returns 计算出的情感指标
 */
export function useSentimentAnalysis(stats: Ref<StatsData>) {
  // 平均情感得分
  const avgScore = computed(() => {
    const s = stats.value.sentiment
    const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0)
    if (total === 0) return 0.5
    return (s.positive || 0) / total
  })

  // 主要情感倾向
  const dominantSentiment = computed(() => {
    const s = stats.value.sentiment
    const pos = s.positive || 0
    const neg = s.negative || 0
    const neu = s.neutral || 0
    if (pos >= neg && pos >= neu) return 'positive'
    if (neg >= pos && neg >= neu) return 'negative'
    return 'neutral'
  })

  // 舆情热度
  const heatLevel = computed(() => {
    const count = stats.value.total_articles
    if (count > 1000) return { label: '极高', level: 3 }
    if (count > 500) return { label: '高', level: 2 }
    if (count > 100) return { label: '中等', level: 1 }
    return { label: '较低', level: 0 }
  })

  // 正面文章占比
  const positiveRate = computed(() => {
    const s = stats.value.sentiment
    const total = (s.positive || 0) + (s.neutral || 0) + (s.negative || 0)
    if (total === 0) return 0
    return Math.round((s.positive || 0) / total * 100)
  })

  // 情感分布数据（用于图表）
  const sentimentDistribution = computed(() => {
    const s = stats.value.sentiment
    return {
      positive: s.positive || 0,
      neutral: s.neutral || 0,
      negative: s.negative || 0
    }
  })

  // 情感状态文本（中文显示）
  const dominantSentimentText = computed(() => {
    const map: Record<string, string> = {
      positive: '正面',
      negative: '负面',
      neutral: '中性'
    }
    return map[dominantSentiment.value] || '中性'
  })

  // 情感状态颜色类名
  const dominantClass = computed(() => {
    const map: Record<string, string> = {
      positive: 'text-green-600',
      negative: 'text-red-600',
      neutral: 'text-gray-600'
    }
    return map[dominantSentiment.value] || 'text-gray-600'
  })

  // 平均得分颜色类名
  const avgScoreClass = computed(() => {
    if (avgScore.value > 0.6) return 'text-green-600'
    if (avgScore.value < 0.4) return 'text-red-600'
    return 'text-gray-600'
  })

  return {
    avgScore,
    dominantSentiment,
    dominantSentimentText,
    heatLevel,
    positiveRate,
    sentimentDistribution,
    dominantClass,
    avgScoreClass
  }
}
