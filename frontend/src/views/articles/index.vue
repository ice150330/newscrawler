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
      striped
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
import { deleteArticle, fetchSources } from '@/service/api';
import { debounce } from '@/utils';
import type { Article, ArticleQuery } from '@/typings/api';
import type { DataTableColumns } from 'naive-ui';
import { useMessage, NTag } from 'naive-ui';

const router = useRouter();
const articleStore = useArticleStore();
const IconifyIcon = Icon;
const message = useMessage();

const searchForm = reactive({
  keyword: '',
  source: null as string | null,
  sentiment: null as string | null,
  dateRange: null as [number, number] | null
});

const sourceOptions = ref<{ label: string; value: string }[]>([]);

const sentimentOptions = [
  { label: '正面', value: 'positive' },
  { label: '中性', value: 'neutral' },
  { label: '负面', value: 'negative' }
];

// 渲染情感标签
function renderSentiment(row: Article) {
  const label = row.sentiment_label;
  if (!label) return h(NTag, { type: 'default' }, '未知');
  
  const type = label === 'positive' ? 'success' : 
               label === 'negative' ? 'error' : 'warning';
  const text = label === 'positive' ? '正面' : 
               label === 'negative' ? '负面' : '中性';
  return h(NTag, { type }, text);
}

const columns: DataTableColumns<Article> = [
  { title: 'ID', key: 'id', width: 80 },
  { title: '标题', key: 'title', ellipsis: { tooltip: true } },
  { title: '来源', key: 'source_name', width: 120 },
  { title: '情感倾向', key: 'sentiment_label', width: 100, render: renderSentiment },
  { 
    title: '发布时间', 
    key: 'publish_time', 
    width: 180,
    render: (row) => row.publish_time ? new Date(row.publish_time).toLocaleString() : '-'
  },
  { 
    title: '采集时间', 
    key: 'crawl_time', 
    width: 180,
    render: (row) => row.crawl_time ? new Date(row.crawl_time).toLocaleString() : '-'
  },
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

const handleSearch = debounce(() => {
  page.value = 1;
  articleStore.fetchArticles(buildQuery()).catch((error: any) => {
    message.error('搜索失败: ' + (error?.message || '未知错误'));
  });
}, 300);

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
  try {
    if (!confirm('确定要删除这篇文章吗？')) return;
    await deleteArticle(id);
    message.success('删除成功');
    await articleStore.fetchArticles(buildQuery());
  } catch (error: any) {
    message.error('删除失败: ' + (error?.message || '未知错误'));
  }
}

function handleRefresh() {
  articleStore.fetchArticles(buildQuery());
}

onMounted(async () => {
  // 获取文章列表
  articleStore.fetchArticles(buildQuery()).catch((error: any) => {
    message.error('加载文章失败: ' + (error?.message || '未知错误'));
  });

  // 获取新闻源列表
  try {
    const { data } = await fetchSources();
    sourceOptions.value = data.map((s: any) => ({
      label: s.name,
      value: s.id
    }));
  } catch (error: any) {
    console.error('获取新闻源失败:', error);
    message.warning('获取新闻源列表失败');
  }
});
</script>
