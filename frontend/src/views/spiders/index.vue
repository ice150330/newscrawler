<template>
  <n-card>
    <template #header>
      <div class="flex items-center justify-between">
        <span class="text-lg font-medium">中国新闻网采集器</span>
        <n-button type="primary" @click="refresh">
          <iconify-icon icon="ep:refresh" class="mr-1" />
          刷新
        </n-button>
      </div>
    </template>

    <!-- 爬虫状态卡片 -->
    <n-grid :x-gap="16" :cols="3" class="mb-6">
      <n-grid-item>
        <n-statistic label="今日采集" :value="spiderStore.todayArticles" />
      </n-grid-item>
      <n-grid-item>
        <n-statistic label="总文章数" :value="spiderStore.totalArticles" />
      </n-grid-item>
      <n-grid-item>
        <n-statistic label="最后更新" :value="lastUpdateTime" />
      </n-grid-item>
    </n-grid>

    <!-- 爬虫控制面板 -->
    <n-card class="mb-4" :bordered="false" embedded>
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-4">
          <n-tag :type="isRunning ? 'success' : 'default'" size="large">
            {{ isRunning ? '运行中' : '已停止' }}
          </n-tag>
          <span class="text-gray-500">中国新闻网新闻采集</span>
        </div>
        <div class="flex items-center gap-2">
          <n-form-item label="采集数量" style="margin-bottom: 0;">
            <n-input-number
              v-model:value="articleCount"
              :min="1"
              :max="100"
              :disabled="isRunning"
              style="width: 120px"
            >
              <template #suffix>篇</template>
            </n-input-number>
          </n-form-item>
          <n-button
            v-if="!isRunning"
            type="primary"
            :loading="spiderStore.loading"
            @click="startSpider"
          >
            <template #icon>
              <iconify-icon icon="ep:video-play" />
            </template>
            开始采集
          </n-button>
          <n-button
            v-else
            type="error"
            @click="stopSpider"
          >
            <template #icon>
              <iconify-icon icon="ep:video-pause" />
            </template>
            停止采集
          </n-button>
          <n-button @click="showLogModal = true">
            <template #icon>
              <iconify-icon icon="ep:document" />
            </template>
            查看日志
          </n-button>
        </div>
      </div>

      <!-- 进度条 -->
      <div v-if="isRunning" class="mt-4">
        <n-progress
          type="line"
          :percentage="progress"
          :indicator-placement="'inside'"
          :processing="true"
        />
        <p class="text-sm text-gray-500 mt-2">{{ currentMessage }}</p>
      </div>
    </n-card>

    <!-- 配置面板 -->
    <n-card title="采集配置" size="small" class="mb-4">
      <n-form inline :show-label="false">
        <n-form-item>
          <n-switch v-model:value="spiderConfig.enabled">
            <template #checked>已启用</template>
            <template #unchecked>已禁用</template>
          </n-switch>
        </n-form-item>
        <n-form-item label="更新间隔">
          <n-input-number
            v-model:value="spiderConfig.update_interval"
            :min="60"
            :step="60"
            style="width: 150px"
          >
            <template #suffix>秒</template>
          </n-input-number>
        </n-form-item>
        <n-form-item>
          <n-button type="primary" @click="saveConfig" :loading="saving">
            保存配置
          </n-button>
        </n-form-item>
      </n-form>
    </n-card>

    <!-- 采集说明 -->
    <n-timeline>
      <n-timeline-item type="info" title="启动采集" content="点击开始采集按钮启动新闻数据抓取" />
      <n-timeline-item type="success" title="数据处理" content="采集完成后自动进行内容清洗和存储" />
      <n-timeline-item type="warning" title="查看结果" content="在文章列表和数据分析页面查看采集结果" />
    </n-timeline>

    <!-- 日志查看器模态框 -->
    <n-modal v-model:show="showLogModal" preset="card" title="爬虫日志" style="width: 800px">
      <n-scrollbar style="height: 400px;">
        <div style="background: #1e1e1e; color: #d4d4d4; padding: 16px; font-family: monospace; font-size: 12px;">
          <div v-for="(log, index) in spiderLogs" :key="index" style="margin-bottom: 4px;">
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
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { Icon } from '@iconify/vue';
import { useSpiderStore } from '@/stores';
import type { Spider } from '@/typings/api';

const spiderStore = useSpiderStore();
const IconifyIcon = Icon;

// 状态
const showLogModal = ref(false);
const saving = ref(false);
const spiderLogs = ref<string[]>([]);
const currentTaskId = ref<string>('');
const progress = ref(0);
const currentMessage = ref('');

// 配置
const spiderConfig = ref({
  enabled: true,
  update_interval: 300,
});

// 采集数量
const articleCount = ref(5);

// 计算属性
const isRunning = computed(() => {
  return currentTaskId.value && spiderStore.runningMap[currentTaskId.value];
});

const lastUpdateTime = computed(() => {
  // 这里可以从store获取最后更新时间
  return '未记录';
});

// 方法
async function refresh() {
  await spiderStore.fetchSpiders();
  await spiderStore.fetchSpiderStats();
  
  // 更新配置
  const spider = spiderStore.spiders[0];
  if (spider) {
    spiderConfig.value.enabled = spider.enabled;
  }
}

async function startSpider() {
  const result = await spiderStore.startSpider('chinanews', articleCount.value);
  if (result.success !== false && result.data?.task_id) {
    currentTaskId.value = result.data.task_id;
    progress.value = 0;
    currentMessage.value = `正在启动爬虫，计划采集 ${articleCount.value} 篇文章...`;
    
    // 添加日志
    spiderLogs.value.push(`[${new Date().toLocaleTimeString()}] [INFO] 爬虫启动，计划采集 ${articleCount.value} 篇文章`);
    
    // 开始轮询状态
    startPolling();
  } else {
    window.$message?.error(result.message || '启动失败');
  }
}

async function stopSpider() {
  if (currentTaskId.value) {
    await spiderStore.stopSpider(currentTaskId.value);
    spiderLogs.value.push(`[${new Date().toLocaleTimeString()}] [INFO] 爬虫停止`);
    currentTaskId.value = '';
    progress.value = 0;
  }
}

async function saveConfig() {
  saving.value = true;
  const result = await spiderStore.updateConfig('chinanews', spiderConfig.value);
  saving.value = false;
  
  if (result.success !== false) {
    window.$message?.success('配置已保存');
  } else {
    window.$message?.error(result.message || '保存失败');
  }
}

let pollInterval: ReturnType<typeof setInterval> | null = null;

function startPolling() {
  if (pollInterval) clearInterval(pollInterval);
  
  pollInterval = setInterval(async () => {
    if (!currentTaskId.value) {
      if (pollInterval) clearInterval(pollInterval);
      return;
    }
    
    const status = await spiderStore.getTaskStatus(currentTaskId.value);
    if (status.data) {
      progress.value = status.data.progress || 0;
      currentMessage.value = status.data.message || '';
      
      // 更新日志
      if (status.data.message) {
        spiderLogs.value.push(`[${new Date().toLocaleTimeString()}] [INFO] ${status.data.message}`);
      }
      
      // 任务完成或失败
      if (status.data.status === 'completed' || status.data.status === 'failed') {
        if (pollInterval) clearInterval(pollInterval);
        if (status.data.status === 'completed') {
          window.$message?.success('采集完成');
        } else {
          window.$message?.error('采集失败: ' + status.data.message);
        }
      }
    }
  }, 2000);
}

onMounted(() => {
  refresh();
});

onUnmounted(() => {
  if (pollInterval) clearInterval(pollInterval);
});
</script>
