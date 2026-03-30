<template>
  <div class="articles-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>文章列表</span>
          <div class="header-actions">
            <el-select v-model="filter.source" placeholder="来源" clearable @change="handleFilter">
              <el-option 
                v-for="item in sourceOptions" 
                :key="item.value" 
                :label="item.label" 
                :value="item.value" 
              />
            </el-select>
            <el-select v-model="filter.sentiment" placeholder="情感" clearable @change="handleFilter">
              <el-option label="正面" value="positive" />
              <el-option label="负面" value="negative" />
              <el-option label="中性" value="neutral" />
            </el-select>
            <el-button type="primary" @click="refresh">
              <el-icon><Refresh /></el-icon>刷新
            </el-button>
          </div>
        </div>
      </template>
      
      <el-table 
        :data="articles" 
        v-loading="loading"
        stripe
        @row-click="handleRowClick"
      >
        <el-table-column type="index" width="50" />
        <el-table-column label="标题" min-width="300">
          <template #default="{ row }">
            <div class="article-title">
              <el-link type="primary" :underline="false">{{ row.title }}</el-link>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="source_name" label="来源" width="120" />
        <el-table-column label="情感" width="100">
          <template #default="{ row }">
            <el-tag :type="getSentimentType(row.sentiment?.label)" size="small">
              {{ getSentimentText(row.sentiment?.label) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publish_time" label="发布时间" width="160" />
        <el-table-column prop="crawl_time" label="采集时间" width="160" />
      </el-table>
      
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getArticles } from '@/api/article'

const router = useRouter()
const loading = ref(false)
const articles = ref([])

const filter = ref({
  source: '',
  sentiment: '',
})

const pagination = ref({
  page: 1,
  pageSize: 20,
  total: 0,
})

const sourceOptions = ref([
  { label: '新浪新闻', value: 'sina' },
  { label: '中新网', value: 'chinanews' },
  { label: '观察者网', value: 'guancha' },
])

// 获取情感标签类型
const getSentimentType = (label) => {
  const map = {
    positive: 'success',
    negative: 'danger',
    neutral: 'info',
  }
  return map[label] || 'info'
}

// 获取情感文本
const getSentimentText = (label) => {
  const map = {
    positive: '正面',
    negative: '负面',
    neutral: '中性',
  }
  return map[label] || '未知'
}

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const res = await getArticles({
      page: pagination.value.page,
      per_page: pagination.value.pageSize,
      source: filter.value.source,
      sentiment: filter.value.sentiment,
    })
    
    if (res.success) {
      articles.value = res.data.items
      pagination.value.total = res.data.total
    }
  } finally {
    loading.value = false
  }
}

// 刷新
const refresh = () => {
  pagination.value.page = 1
  loadData()
}

// 筛选
const handleFilter = () => {
  pagination.value.page = 1
  loadData()
}

// 分页
const handleSizeChange = (val) => {
  pagination.value.pageSize = val
  loadData()
}

const handleCurrentChange = (val) => {
  pagination.value.page = val
  loadData()
}

// 点击行
const handleRowClick = (row) => {
  router.push(`/articles/${row.id}`)
}

onMounted(() => {
  loadData()
})
</script>

<style scoped lang="scss">
.articles-page {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .header-actions {
    display: flex;
    gap: 10px;
  }
  
  .article-title {
    cursor: pointer;
  }
  
  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
