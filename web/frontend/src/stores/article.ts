import { ref } from 'vue';
import { defineStore } from 'pinia';
import { fetchArticles as fetchArticlesApi } from '@/service/api';
import type { Article, ArticleQuery } from '@/typings/api';

export const useArticleStore = defineStore('article', () => {
  const articles = ref<Article[]>([]);
  const loading = ref(false);
  const total = ref(0);

  async function fetchArticles(query: ArticleQuery) {
    loading.value = true;
    try {
      const { data } = await fetchArticlesApi(query);
      if (data) {
        articles.value = data.items || [];
        total.value = data.total || 0;
      }
    } finally {
      loading.value = false;
    }
  }

  return {
    articles,
    loading,
    total,
    fetchArticles
  };
});
