import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    // 侧边栏
    sidebar: {
      opened: true,
    },
    // 页面标题
    title: '',
    // 主题
    theme: 'light',
    // 加载状态
    loading: false,
    // 刷新token定时器
    refreshTimer: null,
  }),
  
  getters: {
    sidebarOpened: (state) => state.sidebar.opened,
  },
  
  actions: {
    // 切换侧边栏
    toggleSidebar() {
      this.sidebar.opened = !this.sidebar.opened
    },
    
    // 设置标题
    setTitle(title) {
      this.title = title
    },
    
    // 设置加载状态
    setLoading(loading) {
      this.loading = loading
    },
    
    // 切换主题
    toggleTheme() {
      this.theme = this.theme === 'light' ? 'dark' : 'light'
    },
  },
  
  persist: true,
})
