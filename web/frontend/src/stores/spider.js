import { defineStore } from 'pinia'
import { getSpiders, runSpider } from '@/api/spider'

export const useSpiderStore = defineStore('spider', {
  state: () => ({
    // 爬虫列表
    spiders: [],
    // 运行状态
    running: {},
    // 加载状态
    loading: false,
  }),
  
  getters: {
    // 启用的爬虫数量
    enabledCount: (state) => {
      return state.spiders.filter(s => s.enabled).length
    },
    
    // 爬虫总数
    totalCount: (state) => state.spiders.length,
  },
  
  actions: {
    // 获取爬虫列表
    async fetchSpiders() {
      try {
        this.loading = true
        const res = await getSpiders()
        if (res.success) {
          this.spiders = res.data
        }
      } finally {
        this.loading = false
      }
    },
    
    // 启动爬虫
    async startSpider(name) {
      try {
        this.running[name] = true
        const res = await runSpider(name)
        if (res.success) {
          ElMessage.success(res.message)
        } else {
          ElMessage.error(res.error || '启动失败')
        }
      } catch (error) {
        ElMessage.error('启动失败: ' + error.message)
      } finally {
        delete this.running[name]
      }
    },
  },
})
