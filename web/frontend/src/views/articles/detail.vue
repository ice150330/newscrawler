<template>
  <div class="article-detail" v-loading="loading">
    <el-page-header @back="goBack" title="文章详情" />
    
    <el-card class="mt-4" v-if="article">
      <template #header>
        <div class="article-header">
          <h1 class="article-title">{{ article.title }}</h1>
          <div class="article-meta">
            <span><el-icon><User /></el-icon> {{ article.author || '未知' }}</span>
            <span><el-icon><OfficeBuilding /></el-icon> {{ article.source_name }}</span>
            <span><el-icon><Clock /></el-icon> {{ article.publish_time }}</span>
            <el-tag :type="getSentimentType(article.sentiment?.overall_label)" size="small">
              {{ getSentimentText(article.sentiment?.overall_label) }}
            </el-tag>
          </div>
        </div>
      </template>
      
      <div class="article-content" v-html="formatContent(article.content)"></div>
      
      <el-divider />
      
      <div class="article-footer">
        <h4>关键词</h4>
        <div class="keywords">
          <el-tag 
            v-for="kw in article.keywords" 
            :key="kw.word"
            class="keyword-tag"
            effect="plain"
          >
            {{ kw.word }} ({{ kw.weight.toFixed(2) }})
          </el-tag>
        </div>
        
        <h4 class="mt-4">情感分析</h4>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="标题情感">
            {{ article.sentiment?.title_label }} ({{ article.sentiment?.title_score?.toFixed(2) }})
          </el-descriptions-item>
          <el-descriptions-item label="正文情感">
            {{ article.sentiment?.content_label }} ({{ article.sentiment?.content_score?.toFixed(2) }})
          </el-descriptions-item>
          <el-descriptions-item label="综合情感">
            {{ article.sentiment?.overall_label }} ({{ article.sentiment?.overall_score?.toFixed(2) }})
          </el-descriptions-item>
        </el-descriptions>
        
        <h4 class="mt-4">原始链接</h4>
        <el-link type="primary" :href="article.url" target="_blank">{{ article.url }}</el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getArticle } from '@/api/article'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const article = ref(null)

// 获取情感类型
const getSentimentType = (label) => {
  const map = { positive: 'success', negative: 'danger', neutral: 'info' }
  return map[label] || 'info'
}

// 获取情感文本
const getSentimentText = (label) => {
  const map = { positive: '正面', negative: '负面', neutral: '中性' }
  return map[label] || '未知'
}

// 格式化内容
const formatContent = (content) => {
  if (!content) return ''
  return content.replace(/\n/g, '<br>')
}

// 返回
const goBack = () => {
  router.back()
}

// 加载数据
onMounted(async () => {
  loading.value = true
  try {
    const res = await getArticle(route.params.id)
    if (res.success) {
      article.value = res.data
    }
  } finally {
    loading.value = false
  }
})
</script>

<style scoped lang="scss">
.article-detail {
  .article-header {
    .article-title {
      font-size: 24px;
      font-weight: bold;
      margin-bottom: 15px;
      line-height: 1.4;
    }
    
    .article-meta {
      display: flex;
      gap: 20px;
      color: #666;
      font-size: 14px;
      
      span {
        display: flex;
        align-items: center;
        gap: 5px;
      }
    }
  }
  
  .article-content {
    font-size: 16px;
    line-height: 1.8;
    color: #333;
  }
  
  .article-footer {
    .keywords {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    
    .keyword-tag {
      margin-right: 0;
    }
  }
  
  .mt-4 {
    margin-top: 20px;
  }
}
</style>
