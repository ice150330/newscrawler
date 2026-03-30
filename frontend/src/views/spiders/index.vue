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

    <n-data-table :columns="columns" :data="spiderStore.spiders" :loading="spiderStore.loading" />

    <n-divider />

    <n-timeline>
      <n-timeline-item type="info" title="启动爬虫" content="点击启动按钮开始采集新闻数据" />
      <n-timeline-item type="success" title="数据分析" content="采集完成后自动进行情感分析" />
      <n-timeline-item type="warning" title="查看结果" content="在数据大屏和文章列表中查看结果" />
    </n-timeline>
  </n-card>
</template>

<script setup lang="ts">
import { h, onMounted } from 'vue';
import { Icon } from '@iconify/vue';
import type { DataTableColumns } from 'naive-ui';
import { useSpiderStore } from '@/stores';
import type { Spider } from '@/typings/api';

const spiderStore = useSpiderStore();
const IconifyIcon = Icon;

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
    render(row) {
      return h('n-button', {
        type: 'primary',
        size: 'small',
        disabled: !row.enabled,
        loading: spiderStore.runningMap[row.name],
        onClick: () => spiderStore.startSpider(row.name)
      }, '启动');
    }
  }
];

function refresh() {
  spiderStore.fetchSpiders();
}

onMounted(() => {
  spiderStore.fetchSpiders();
});
</script>
