<template>
  <div class="spiders-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>爬虫管理</span>
          <el-button type="primary" @click="refresh">
            <el-icon><Refresh /></el-icon>刷新
          </el-button>
        </div>
      </template>
      
      <el-table :data="spiderStore.spiders" v-loading="spiderStore.loading">
        <el-table-column type="index" width="50" />
        <el-table-column prop="name" label="爬虫名称" width="150" />
        <el-table-column prop="source_name" label="新闻源" />
        <el-table-column prop="description" label="描述" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.enabled ? 'success' : 'info'">
              {{ row.enabled ? '已启用' : '已禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              size="small"
              :loading="spiderStore.running[row.name]"
              @click="startSpider(row)"
              :disabled="!row.enabled"
            >
              启动
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 说明 -->
    <el-card class="mt-4">
      <template #header>
        <span>使用说明</span>
      </template>
      <el-timeline>
        <el-timeline-item type="primary">
          <h4>启动爬虫</h4>
          <p>点击"启动"按钮开始采集新闻数据。爬虫会自动访问新闻网站并提取文章。</p>
        </el-timeline-item>
        <el-timeline-item type="success">
          <h4>数据分析</h4>
          <p>采集完成后，系统会自动进行情感分析和关键词提取。</p>
        </el-timeline-item>
        <el-timeline-item type="warning">
          <h4>查看结果</h4>
          <p>在"数据大屏"和"文章列表"中查看采集和分析结果。</p>
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useSpiderStore } from '@/stores/spider'

const spiderStore = useSpiderStore()

// 启动爬虫
const startSpider = async (row) => {
  await spiderStore.startSpider(row.name)
}

// 刷新
const refresh = () => {
  spiderStore.fetchSpiders()
}

onMounted(() => {
  spiderStore.fetchSpiders()
})
</script>

<style scoped lang="scss">
.spiders-page {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .mt-4 {
    margin-top: 20px;
  }
  
  h4 {
    margin: 0 0 8px 0;
    font-weight: 600;
  }
  
  p {
    margin: 0;
    color: #666;
  }
}
</style>
