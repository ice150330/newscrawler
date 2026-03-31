<template>
  <!-- 阅读进度条 -->
  <n-progress
    v-if="article"
    type="line"
    :percentage="readingProgress"
    :show-indicator="false"
    status="success"
    class="fixed top-0 left-0 right-0 z-50 h-1"
  />

  <!-- 加载状态 -->
  <n-card v-if="loading">
    <n-skeleton text :repeat="2" />
    <n-divider />
    <n-skeleton text :repeat="10" />
  </n-card>

  <!-- 文章内容 -->
  <n-card v-else-if="article">
    <template #header>
      <n-page-header @back="$router.back()">
        <template #title>
          <span class="text-xl font-medium">{{ article.title }}</span>
        </template>
      </n-page-header>
    </template>

    <div class="space-y-6">
      <!-- 元信息 -->
      <div class="flex items-center gap-4 text-gray-500 text-sm">
        <span><iconify-icon icon="ep:user" class="inline mr-1" />{{ article.author || '未知' }}</span>
        <span><iconify-icon icon="ep:office-building" class="inline mr-1" />{{ article.sourceName }}</span>
        <span><iconify-icon icon="ep:clock" class="inline mr-1" />{{ article.publishTime }}</span>
        <n-tag :type="getSentimentInfo(article.sentiment?.overallLabel).type" size="small">
          {{ getSentimentInfo(article.sentiment?.overallLabel).label }}
        </n-tag>
      </div>

      <!-- 内容 -->
      <div class="text-gray-700 leading-relaxed whitespace-pre-wrap">
        {{ article.content }}
      </div>

      <n-divider />

      <!-- 关键词 -->
      <div>
        <h4 class="font-medium mb-3">关键词</h4>
        <div class="flex flex-wrap gap-2">
          <n-tag v-for="kw in article.keywords" :key="kw.word" size="large">
            {{ kw.word }}
            <span class="text-xs opacity-60 ml-1">({{ kw.weight.toFixed(2) }})</span>
          </n-tag>
        </div>
      </div>

      <!-- 情感分析 -->
      <div>
        <h4 class="font-medium mb-3">情感分析</h4>
        <n-descriptions :columns="2" bordered>
          <n-descriptions-item label="标题情感">
            {{ article.sentiment?.titleLabel }} ({{ article.sentiment?.titleScore?.toFixed(2) }})
          </n-descriptions-item>
          <n-descriptions-item label="正文情感">
            {{ article.sentiment?.contentLabel }} ({{ article.sentiment?.contentScore?.toFixed(2) }})
          </n-descriptions-item>
          <n-descriptions-item label="综合情感">
            {{ article.sentiment?.overallLabel }} ({{ article.sentiment?.overallScore?.toFixed(2) }})
          </n-descriptions-item>
        </n-descriptions>
      </div>

      <!-- 原文链接 -->
      <div>
        <h4 class="font-medium mb-3">原文链接</h4>
        <n-button text tag="a" :href="article.url" target="_blank" type="primary">
          {{ article.url }}
        </n-button>
      </div>

      <n-divider />

      <!-- 相关文章推荐 -->
      <div v-if="relatedArticles.length > 0">
        <h4 class="font-medium mb-3">相关文章</h4>
        <n-list>
          <n-list-item
            v-for="item in relatedArticles"
            :key="item.id"
            class="cursor-pointer hover:bg-gray-50"
            @click="router.push(`/articles/${item.id}`)"
          >
            <div class="flex items-center justify-between">
              <span class="flex-1 truncate mr-4">{{ item.title }}</span>
              <n-tag :type="getSentimentInfo(item.sentiment?.overallLabel).type" size="small">
                {{ getSentimentInfo(item.sentiment?.overallLabel).label }}
              </n-tag>
            </div>
          </n-list-item>
        </n-list>
      </div>
    </div>
  </n-card>

  <!-- 空状态 -->
  <n-card v-else>
    <n-empty description="文章不存在或已被删除" />
  </n-card>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { Icon } from '@iconify/vue';
import { fetchArticle, fetchRelatedArticles as fetchRelatedArticlesApi } from '@/service/api';
import { getSentimentInfo } from '@/utils';
import type { ArticleDetail, Article } from '@/typings/api';

const route = useRoute();
const router = useRouter();
const article = ref<ArticleDetail | null>(null);
const relatedArticles = ref<Article[]>([]);
const loading = ref(true);
const readingProgress = ref(0);
const IconifyIcon = Icon;

function updateReadingProgress() {
  const scrollTop = window.scrollY || document.documentElement.scrollTop;
  const scrollHeight = document.documentElement.scrollHeight - document.documentElement.clientHeight;
  readingProgress.value = scrollHeight > 0 ? Math.round((scrollTop / scrollHeight) * 100) : 0;
}

async function fetchRelatedArticles(articleId: number) {
  try {
    const { data } = await fetchRelatedArticlesApi(articleId);
    relatedArticles.value = data || [];
  } catch (error) {
    console.error('获取相关文章失败:', error);
  }
}

onMounted(async () => {
  const id = Number(route.params.id);
  try {
    const { data } = await fetchArticle(id);
    article.value = data;
    // 获取相关文章
    await fetchRelatedArticles(id);
  } catch (error) {
    console.error('获取文章失败:', error);
  } finally {
    loading.value = false;
  }
  // 添加滚动监听
  window.addEventListener('scroll', updateReadingProgress);
});

onUnmounted(() => {
  window.removeEventListener('scroll', updateReadingProgress);
});
</script>
