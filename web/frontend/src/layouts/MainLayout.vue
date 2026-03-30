<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside 
      :width="appStore.sidebarOpened ? '220px' : '64px'"
      class="sidebar"
    >
      <div class="logo">
        <el-icon :size="28" color="#fff"><Reading /></el-icon>
        <span v-show="appStore.sidebarOpened" class="logo-text">舆情分析</span>
      </div>
      
      <el-menu
        :default-active="$route.path"
        :collapse="!appStore.sidebarOpened"
        :collapse-transition="false"
        router
        background-color="transparent"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataLine /></el-icon>
          <template #title>数据大屏</template>
        </el-menu-item>
        
        <el-menu-item index="/articles">
          <el-icon><Document /></el-icon>
          <template #title>文章列表</template>
        </el-menu-item>
        
        <el-menu-item index="/analysis">
          <el-icon><TrendCharts /></el-icon>
          <template #title>舆情分析</template>
        </el-menu-item>
        
        <el-menu-item index="/spiders">
          <el-icon><Cpu /></el-icon>
          <template #title>爬虫管理</template>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container>
      <!-- 头部 -->
      <el-header class="header">
        <div class="header-left">
          <el-icon 
            class="fold-btn"
            :size="20"
            @click="appStore.toggleSidebar()"
          >
            <Fold v-if="appStore.sidebarOpened" />
            <Expand v-else />
          </el-icon>
          <breadcrumb />
        </div>
        
        <div class="header-right">
          <el-tooltip content="刷新数据">
            <el-icon class="action-btn" :size="18" @click="refresh">
              <Refresh />
            </el-icon>
          </el-tooltip>
          
          <el-tooltip :content="isDark ? '切换亮色' : '切换暗色'">
            <el-icon class="action-btn" :size="18" @click="toggleTheme">
              <Sunny v-if="isDark" />
              <Moon v-else />
            </el-icon>
          </el-tooltip>
        </div>
      </el-header>
      
      <!-- 主内容区 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade-transform" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import Breadcrumb from '@/components/Breadcrumb.vue'

const route = useRoute()
const appStore = useAppStore()
const isDark = ref(false)

// 切换主题
const toggleTheme = () => {
  isDark.value = !isDark.value
  document.documentElement.setAttribute('data-theme', isDark.value ? 'dark' : 'light')
}

// 刷新页面
const refresh = () => {
  window.location.reload()
}
</script>

<style scoped lang="scss">
.main-layout {
  height: 100vh;
}

.sidebar {
  background: linear-gradient(180deg, #1a1f3d 0%, #2d3561 100%);
  transition: width 0.3s;
  
  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 20px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    
    .logo-text {
      color: #fff;
      font-size: 18px;
      font-weight: bold;
      margin-left: 12px;
      white-space: nowrap;
    }
  }
  
  :deep(.el-menu) {
    border-right: none;
    margin-top: 10px;
    
    .el-menu-item {
      height: 50px;
      line-height: 50px;
      
      &:hover {
        background-color: rgba(255, 255, 255, 0.05) !important;
      }
      
      &.is-active {
        background-color: rgba(64, 158, 255, 0.15) !important;
      }
    }
  }
}

.header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  
  .header-left {
    display: flex;
    align-items: center;
    
    .fold-btn {
      cursor: pointer;
      color: #666;
      margin-right: 15px;
      
      &:hover {
        color: var(--primary-color);
      }
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 20px;
    
    .action-btn {
      cursor: pointer;
      color: #666;
      
      &:hover {
        color: var(--primary-color);
      }
    }
  }
}

.main-content {
  background: var(--bg-color);
  padding: 20px;
  overflow-y: auto;
}

// 过渡动画
.fade-transform-enter-active,
.fade-transform-leave-active {
  transition: all 0.3s;
}

.fade-transform-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.fade-transform-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
