<template>
  <n-layout class="h-screen" has-sider>
    <!-- 侧边栏 -->
    <n-layout-sider
      bordered
      collapse-mode="width"
      :collapsed-width="64"
      :width="240"
      :collapsed="collapsed"
      show-trigger
      @collapse="collapsed = true"
      @expand="collapsed = false"
    >
      <div class="h-16 flex items-center justify-center border-b">
        <span class="text-lg font-bold text-primary">{{ collapsed ? 'N' : '新闻舆情' }}</span>
      </div>
      <n-menu
        :collapsed="collapsed"
        :collapsed-width="64"
        :options="menuOptions"
        :value="activeKey"
        @update:value="handleMenuClick"
      />
    </n-layout-sider>

    <!-- 主内容区 -->
    <n-layout>
      <n-layout-header bordered class="h-16 flex items-center justify-between px-6">
        <n-breadcrumb>
          <n-breadcrumb-item>首页</n-breadcrumb-item>
          <n-breadcrumb-item>{{ route.meta.title || '仪表盘' }}</n-breadcrumb-item>
        </n-breadcrumb>
        <div class="flex items-center gap-4">
          <n-tooltip placement="bottom">
            <template #trigger>
              <n-button circle quaternary @click="toggleTheme">
                <iconify-icon :icon="isDark ? 'ep:sunny' : 'ep:moon'" class="text-lg" />
              </n-button>
            </template>
            {{ isDark ? '切换亮色' : '切换暗色' }}
          </n-tooltip>
          <n-dropdown :options="userOptions" @select="handleUserSelect">
            <n-button quaternary>
              <iconify-icon icon="ep:user" class="mr-2" />
              管理员
            </n-button>
          </n-dropdown>
        </div>
      </n-layout-header>

      <n-layout-content class="p-6 bg-gray-50" content-style="height: calc(100vh - 64px); overflow: auto;">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </n-layout-content>
    </n-layout>
  </n-layout>
</template>

<script setup lang="ts">
import { computed, h, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Icon } from '@iconify/vue';
import type { MenuOption, DropdownOption } from 'naive-ui';

const route = useRoute();
const router = useRouter();
const collapsed = ref(false);
const isDark = ref(false);
const IconifyIcon = Icon;

const activeKey = computed(() => route.path);

const menuOptions: MenuOption[] = [
  {
    key: '/dashboard',
    icon: () => h(IconifyIcon, { icon: 'ep:data-board' }),
    label: '数据大屏'
  },
  {
    key: '/articles',
    icon: () => h(IconifyIcon, { icon: 'ep:document' }),
    label: '文章列表'
  },
  {
    key: '/spiders',
    icon: () => h(IconifyIcon, { icon: 'ep:download' }),
    label: '爬虫管理'
  },
  {
    key: '/analysis',
    icon: () => h(IconifyIcon, { icon: 'ep:pie-chart' }),
    label: '舆情分析'
  },
  {
    key: '/mining',
    icon: () => h(IconifyIcon, { icon: 'ep:data-analysis' }),
    label: '深度洞察'
  }
];

const userOptions: DropdownOption[] = [
  { label: '个人设置', key: 'settings', icon: () => h(IconifyIcon, { icon: 'ep:setting' }) },
  { label: '退出登录', key: 'logout', icon: () => h(IconifyIcon, { icon: 'ep:logout' }) }
];

function handleMenuClick(key: string) {
  router.push(key);
}

function handleUserSelect(key: string) {
  if (key === 'logout') {
    localStorage.removeItem('token');
    router.push('/login');
  }
}

function toggleTheme() {
  isDark.value = !isDark.value;
  document.documentElement.classList.toggle('dark', isDark.value);
}
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
