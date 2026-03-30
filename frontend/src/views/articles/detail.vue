<template>
  <n-card v-if="article">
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
        <n-tag :type="getSentimentType(article.sentiment?.overallLabel)" size="small">
          {{ getSentimentText(article.sentiment?.overallLabel) }}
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
    </div>
  </n-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { Icon } from '@iconify/vue';
import { fetchArticle } from '@/service/api';
import type { ArticleDetail } from '@/typings/api';

const route = useRoute();
const article = ref<ArticleDetail | null>(null);
const IconifyIcon = Icon;

function getSentimentType(label?: string): 'success' | 'error' | 'warning' {
  if (label === 'positive') return 'success';
  if (label === 'negative') return 'error';
  return 'warning';
}

function getSentimentText(label?: string): string {
  if (label === 'positive') return '正面';
  if (label === 'negative') return '负面';
  return '中性';
}

onMounted(async () => {
  const id = Number(route.params.id);
  const { data } = await fetchArticle(id);
  article.value = data;
});
</script>
