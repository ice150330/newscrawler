import { defineStore } from 'pinia'
import { getStats, getSentimentTrend, getHotKeywords } from '@/api/stats'

export const useStatsStore = defineStore('stats', {
  state: () => ({
    // 统计数据
    stats: {
      totalArticles: 0,
      todayArticles: 0,
      sentiment: {},
      sources: {},
    },
    // 情感趋势
    sentimentTrend: [],
    // 热门关键词
    hotKeywords: [],
    // 加载状态
    loading: false,
  }),
  
  getters: {
    // 正面占比
    positiveRate: (state) => {
      const sentiment = state.stats.sentiment
      const total = Object.values(sentiment).reduce((a, b) => a + b, 0)
      if (total === 0) return 0
      return ((sentiment.positive || 0) / total * 100).toFixed(1)
    },
    
    // 来源列表
    sourceList: (state) => {
      return Object.entries(state.stats.sources).map(([name, count]) => ({
        name,
        count,
      }))
    },
  },
  
  actions: {
    // 获取统计数据
    async fetchStats() {
      try {
        this.loading = true
        const res = await getStats()
        if (res.success) {
          this.stats = res.data
        }
      } finally {
        this.loading = false
      }
    },
    
    // 获取情感趋势
    async fetchSentimentTrend(days = 7) {
      try {
        const res = await getSentimentTrend(days)
        if (res.success) {
          this.sentimentTrend = res.data
        }
      } catch (error) {
        console.error('获取情感趋势失败:', error)
      }
    },
    
    // 获取热门关键词
    async fetchHotKeywords(days = 7) {
      try {
        const res = await getHotKeywords(days)
        if (res.success) {
          this.hotKeywords = res.data
        }
      } catch (error) {
        console.error('获取热门关键词失败:', error)
      }
    },
  },
})
