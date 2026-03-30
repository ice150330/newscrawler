<template>
  <n-card>
    <template #header>
      <div class="flex items-center justify-between">
        <span class="text-lg font-medium">文章列表</span>
        <n-button type="primary" @click="handleRefresh">
          <iconify-icon icon="ep:refresh" class="mr-1" />
          刷新
        </n-button>
      </div>
    </template>

    <!-- 搜索栏 -->
    <div class="flex gap-4 mb-6 flex-wrap">
      <n-input v-model:value="searchForm.keyword" placeholder="搜索标题/关键词" clearable style="width: 200px" />
      <n-select v-model:value="searchForm.source" :options="sourceOptions" placeholder="新闻源" clearable style="width: 150px" />
      <n-select v-model:value="searchForm.sentiment" :options="sentimentOptions" placeholder="情感倾向" clearable style="width: 150px" />
      <n-date-picker v-model:value="searchForm.dateRange" type="daterange" clearable placeholder="选择日期范围" />
      <n-button type="primary" @click="handleSearch">搜索</n-button>
      <n-button @click="handleReset">重置</n-button>
    </div>

    <!-- 数据表格 -->
    <n-data-table
      :columns="columns"
      :data="articleStore.articles"
      :loading="articleStore.loading"
      :pagination="pagination"
      remote
      @update:page="handlePageChange"
      @update:page-size="handlePageSizeChange"
    />
  </n-card>
</template>

<script setup lang="ts">
import { reactive, ref, onMounted, h, computed } from 'vue';
import { useRouter } from 'vue-router';
import { Icon } from '@iconify/vue';
import { useArticleStore } from '@/stores';
import { deleteArticle } from '@/service/api';
import type { Article, ArticleQuery } from '@/typings/api';
import type { DataTableColumns } from 'naive-ui';

const router = useRouter();
const articleStore = useArticleStore();
const IconifyIcon = Icon;

const searchForm = reactive({
  keyword: '',
  source: null as string | null,
  sentiment: null as string | null,
  dateRange: null as [number, number] | null
});

const sourceOptions = [
  { label: '新浪新闻', value: 'sina' },
  { label: '中国新闻网', value: 'chinanews' },
  { label: '观察者网', value: 'guancha' },
  { label: '澎湃新闻', value: 'thepaper' }
];

const sentimentOptions = [
  { label: '正面', value: 'positive' },
  { label: '中性', value: 'neutral' },
  { label: '负面', value: 'negative' }
];

const columns: DataTableColumns<Article> = [
  { title: 'ID', key: 'id', width: 80 },
  { title: '标题', key: 'title', ellipsis: { tooltip: true } },
  { title: '来源', key: 'sourceName', width: 120 },
  { title: '情感倾向', key: 'sentiment', width: 100, render: renderSentiment },
  { title: '发布时间', key: 'publishTime', width: 180 },
  { title: '采集时间', key: 'createdAt', width: 180 },
  {
    title: '操作',
    key: 'actions',
    width: 150,
    render: (row) => h('div', { class: 'space-x-2' }, [
      h('n-button', {
        size: 'small',
        onClick: () => handleView(row.id)
      }, '查看'),
      h('n-button', {
        size: 'small',
        type: 'error',
        onClick: () => handleDelete(row.id)
      }, '删除')
    ])
  }
];

function renderSentiment(row: Article) {
  const sentiment = row.sentiment;
  if (!sentiment) return h('n-tag', { type: 'default' }, '未知');
  const type = sentiment.label === 'positive' ? 'success' : 
               sentiment.label === 'negative' ? 'error' : 'warning';
  const text = sentiment.label === 'positive' ? '正面' : 
               sentiment.label === 'negative' ? '负面' : '中性';
  return h('n-tag', { type }, text);
}

const page = ref(1);
const pageSize = ref(20);

const pagination = computed(() => ({
  page: page.value,
  pageSize: pageSize.value,
  pageSizes: [10, 20, 50, 100],
  showSizePicker: true,
  itemCount: articleStore.total,
  pageCount: Math.ceil(articleStore.total / pageSize.value) || 1
}));

function buildQuery(): ArticleQuery {
  return {
    page: page.value,
    size: pageSize.value,
    keyword: searchForm.keyword || undefined,
    source: searchForm.source || undefined,
    sentiment: searchForm.sentiment || undefined,
    startDate: searchForm.dateRange ? new Date(searchForm.dateRange[0]).toISOString() : undefined,
    endDate: searchForm.dateRange ? new Date(searchForm.dateRange[1]).toISOString() : undefined
  };
}

function handleSearch() {
  page.value = 1;
  articleStore.fetchArticles(buildQuery());
}

function handleReset() {
  searchForm.keyword = '';
  searchForm.source = null;
  searchForm.sentiment = null;
  searchForm.dateRange = null;
  handleSearch();
}

function handlePageChange(newPage: number) {
  page.value = newPage;
  articleStore.fetchArticles(buildQuery());
}

function handlePageSizeChange(newSize: number) {
  pageSize.value = newSize;
  page.value = 1;
  articleStore.fetchArticles(buildQuery());
}

function handleView(id: number) {
  router.push(`/articles/${id}`);
}

async function handleDelete(id: number) {
  if (!confirm('确定要删除这篇文章吗？')) return;
  await deleteArticle(id);
  articleStore.fetchArticles(buildQuery());
}

function handleRefresh() {
  articleStore.fetchArticles(buildQuery());
}

onMounted(() => {
  articleStore.fetchArticles(buildQuery());
});
</script>
