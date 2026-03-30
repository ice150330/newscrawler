<template>
  <n-layout has-sider class="h-screen">
    <!-- 侧边栏 -->
    <n-layout-sider
      bordered
      collapse-mode="width"
      :collapsed-width="64"
      :width="220"
      :collapsed="appStore.sidebarCollapsed"
      :native-scrollbar="false"
      class="bg-[#001529]"
    >
      <div class="h-16 flex items-center justify-center text-white text-xl font-bold">
        <icon-ep:reading v-if="appStore.sidebarCollapsed" class="text-2xl" />
        <template v-else>新闻舆情分析</template>
      </div>
      
      <n-menu
        :value="activeKey"
        :collapsed="appStore.sidebarCollapsed"
        :collapsed-width="64"
        :collapsed-icon-size="22"
        :options="menuOptions"
        :theme-overrides="{ itemTextColor: '#fff', itemIconColor: '#fff' }"
        @update:value="handleMenuSelect"
      />
    </n-layout-sider>

    <n-layout>
      <!-- 头部 -->
      <n-layout-header bordered class="h-16 px-4 flex items-center justify-between bg-white">
        <div class="flex items-center gap-4">
          <n-button text @click="appStore.toggleSidebar">
            <icon-ep:fold v-if="!appStore.sidebarCollapsed" class="text-xl" />
            <icon-ep:expand v-else class="text-xl" />
          </n-button>
          <breadcrumb />
        </div>
        
        <div class="flex items-center gap-4">
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button text @click="refresh">
                <icon-ep:refresh class="text-lg" />
              </n-button>
            </template>
            刷新数据
          </n-tooltip>
        </div>
      </n-layout-header>

      <!-- 内容区 -->
      <n-layout-content embedded :native-scrollbar="false" class="p-4 bg-[#f0f2f5]">
        <router-view v-slot="{ Component }">
          <transition name="fade-slide" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup lang="ts">
import { computed, h } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import type { MenuOption } from 'naive-ui';
import { useAppStore } from '@/stores';
import Breadcrumb from './components/breadcrumb.vue';

const route = useRoute();
const router = useRouter();
const appStore = useAppStore();

const activeKey = computed(() => route.path);

const menuOptions: MenuOption[] = [
  {
    label: '数据大屏',
    key: '/dashboard',
    icon: () => h('icon', { class: 'icon-ep:data-line' })
  },
  {
    label: '文章列表',
    key: '/articles',
    icon: () => h('icon', { class: 'icon-ep:document' })
  },
  {
    label: '舆情分析',
    key: '/analysis',
    icon: () => h('icon', { class: 'icon-ep:trend-charts' })
  },
  {
    label: '爬虫管理',
    key: '/spiders',
    icon: () => h('icon', { class: 'icon-ep:cpu' })
  }
];

function handleMenuSelect(key: string) {
  router.push(key);
}

function refresh() {
  location.reload();
}
</script>

<style scoped>
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
