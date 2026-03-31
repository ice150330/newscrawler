<template>
  <n-card>
    <template #header>
      <div class="flex items-center justify-between">
        <span class="text-lg font-medium">爬虫管理</span>
        <n-button type="primary" @click="refresh">
          <iconify-icon icon="ep:refresh" class="mr-1" />
          刷新
        </n-button>
      </div>
    </template>

    <!-- 统计信息卡片 -->
    <n-grid :x-gap="16" :cols="4" class="mb-6">
      <n-grid-item>
        <n-statistic label="爬虫总数" :value="spiderStore.spiders.length" />
      </n-grid-item>
      <n-grid-item>
        <n-statistic label="运行中" :value="runningCount" />
      </n-grid-item>
      <n-grid-item>
        <n-statistic label="已启用" :value="enabledCount" />
      </n-grid-item>
      <n-grid-item>
        <n-statistic label="今日采集" :value="todayCount" />
      </n-grid-item>
    </n-grid>

    <n-data-table :columns="columns" :data="spiderStore.spiders" :loading="spiderStore.loading" />

    <n-divider />

    <n-timeline>
      <n-timeline-item type="info" title="启动爬虫" content="点击启动按钮开始采集新闻数据" />
      <n-timeline-item type="success" title="数据分析" content="采集完成后自动进行情感分析" />
      <n-timeline-item type="warning" title="查看结果" content="在数据大屏和文章列表中查看结果" />
    </n-timeline>

    <!-- 配置对话框 -->
    <SpiderConfigModal
      v-model:show="showConfigModal"
      :spider-name="selectedSpider?.name || ''"
      :initial-config="{
        enabled: selectedSpider?.enabled ?? true,
        update_interval: 300
      }"
      @save="handleSaveConfig"
    />

    <!-- 日志查看器模态框 -->
    <n-modal v-model:show="showLogModal" preset="card" title="爬虫日志" style="width: 800px">
      <n-scrollbar style="height: 400px;">
        <div style="background: #1e1e1e; color: #d4d4d4; padding: 16px; font-family: monospace;">
          <div v-for="(log, index) in spiderLogs" :key="index" style="margin-bottom: 8px;">
            {{ log }}
          </div>
        </div>
      </n-scrollbar>
      <template #footer>
        <n-button @click="showLogModal = false">关闭</n-button>
      </template>
    </n-modal>
  </n-card>
</template>

<script setup lang="ts">
import { h, onMounted, ref, computed } from 'vue';
import { Icon } from '@iconify/vue';
import type { DataTableColumns } from 'naive-ui';
import { useSpiderStore } from '@/stores';
import type { Spider } from '@/typings/api';
import SpiderActions from './components/spider-actions.vue';
import SpiderConfigModal from './components/spider-config-modal.vue';

const spiderStore = useSpiderStore();
const IconifyIcon = Icon;

// 日志查看器相关
const showLogModal = ref(false);
const spiderLogs = ref<string[]>([]);
const currentSpider = ref<string>('');

// 配置对话框相关
const showConfigModal = ref(false);
const selectedSpider = ref<Spider | null>(null);

// 统计信息计算属性
const runningCount = computed(() => {
  return Object.values(spiderStore.runningMap).filter(Boolean).length;
});

const enabledCount = computed(() => {
  return spiderStore.spiders.filter(s => s.enabled).length;
});

const todayCount = computed(() => spiderStore.todayArticles);

const columns: DataTableColumns<Spider> = [
  { title: '爬虫名称', key: 'name' },
  { title: '新闻源', key: 'sourceName' },
  { title: '描述', key: 'description' },
  {
    title: '状态',
    key: 'enabled',
    render(row) {
      return h('n-tag', { type: row.enabled ? 'success' : 'default' }, row.enabled ? '已启用' : '已禁用');
    }
  },
  {
    title: '操作',
    key: 'actions',
    width: 240,
    render(row) {
      return h(SpiderActions, {
        enabled: row.enabled,
        loading: spiderStore.runningMap[row.name] ?? false,
        onStart: () => spiderStore.startSpider(row.name),
        onConfig: () => openConfig(row),
        onStop: () => stopSpider(row.name),
        onLogs: () => openLogs(row.name)
      });
    }
  }
];

function refresh() {
  spiderStore.fetchSpiders();
  spiderStore.fetchSpiderStats();
}

function openConfig(row: Spider) {
  selectedSpider.value = row;
  showConfigModal.value = true;
}

async function handleSaveConfig(name: string, config: { enabled: boolean; update_interval: number }) {
  const res = await spiderStore.updateConfig(name, config);
  if (res.success !== false) {
    window.$message?.success('配置已保存');
    // 刷新列表
    spiderStore.fetchSpiders();
  } else {
    window.$message?.error(res.message || '保存失败');
  }
}

function stopSpider(name: string) {
  window.$message?.info(`停止爬虫: ${name}`);
  spiderStore.runningMap[name] = false;
}

function openLogs(spiderName: string) {
  currentSpider.value = spiderName;
  spiderLogs.value = [
    `[${new Date().toLocaleTimeString()}] [INFO] 爬虫 ${spiderName} 启动`,
    `[${new Date().toLocaleTimeString()}] [INFO] 开始采集数据...`,
    `[${new Date().toLocaleTimeString()}] [INFO] 已采集 10 篇文章`,
    `[${new Date().toLocaleTimeString()}] [INFO] 正在处理第 11-20 篇文章`,
    `[${new Date().toLocaleTimeString()}] [INFO] 数据采集完成`,
    `[${new Date().toLocaleTimeString()}] [INFO] 爬虫 ${spiderName} 停止`,
  ];
  showLogModal.value = true;
}

onMounted(() => {
  spiderStore.fetchSpiders();
  spiderStore.fetchSpiderStats();
});
</script>
