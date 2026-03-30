import { ref, computed } from 'vue';
import { defineStore } from 'pinia';

export const useAppStore = defineStore('app', () => {
  // 侧边栏折叠状态
  const sidebarCollapsed = ref(false);

  // 主题
  const theme = ref<'light' | 'dark'>('light');

  // 页面加载状态
  const loading = ref(false);

  // 是否折叠
  const isCollapsed = computed(() => sidebarCollapsed.value);

  // 切换侧边栏
  function toggleSidebar() {
    sidebarCollapsed.value = !sidebarCollapsed.value;
  }

  // 设置侧边栏状态
  function setSidebar(collapsed: boolean) {
    sidebarCollapsed.value = collapsed;
  }

  // 切换主题
  function toggleTheme() {
    theme.value = theme.value === 'light' ? 'dark' : 'light';
    localStorage.setItem('theme', theme.value);
  }

  return {
    sidebarCollapsed,
    theme,
    loading,
    isCollapsed,
    toggleSidebar,
    setSidebar,
    toggleTheme
  };
});
