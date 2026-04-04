<template>
  <div class="spider-container">
    <!-- 顶部控制面板 - 参数选择 -->
    <n-card class="control-card" size="small">
      <template #header>
        <div class="card-header">
          <span class="title">爬虫参数配置</span>
          <n-tag :type="isRunning ? 'success' : 'default'" size="small">
            <template #icon>
              <iconify-icon :icon="isRunning ? 'ep:loading' : 'ep:circle-check'" :class="{ 'animate-spin': isRunning }" />
            </template>
            {{ isRunning ? '运行中' : '就绪' }}
          </n-tag>
        </div>
      </template>

      <div class="control-form">
        <!-- 参数选择 -->
        <div class="form-row">
          <div class="form-item">
            <label>采集数量</label>
            <n-input-number
              v-model:value="articleCount"
              :min="1"
              :max="100"
              :disabled="isRunning"
              style="width: 120px"
            >
              <template #suffix>篇</template>
            </n-input-number>
          </div>
          
          <div class="form-item">
            <label>请求延迟</label>
            <n-input-number
              v-model:value="delaySeconds"
              :min="0"
              :max="10"
              :disabled="isRunning"
              style="width: 100px"
            >
              <template #suffix>秒</template>
            </n-input-number>
          </div>

          <div class="form-item">
            <label>新闻源</label>
            <n-select
              v-model:value="selectedSource"
              :options="sourceOptions"
              :disabled="isRunning"
              style="width: 150px"
            />
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-row">
          <n-button
            v-if="!isRunning"
            type="primary"
            size="large"
            :loading="starting"
            @click="handleStartSpider"
          >
            <template #icon>
              <iconify-icon icon="ep:video-play" />
            </template>
            开始采集
          </n-button>
          <n-button
            v-else
            type="error"
            size="large"
            :loading="stopping"
            @click="handleStopSpider"
          >
            <template #icon>
              <iconify-icon icon="ep:video-pause" />
            </template>
            停止采集
          </n-button>
          
          <n-button @click="refreshHistory" :loading="loadingHistory">
            <template #icon>
              <iconify-icon icon="ep:refresh" />
            </template>
            刷新历史
          </n-button>
        </div>

        <!-- 进度显示 -->
        <div v-if="isRunning || hasTaskEnded" class="progress-area">
          <n-progress
            type="line"
            :percentage="Math.round(progress)"
            :indicator-placement="'inside'"
            :processing="isRunning"
            :status="progressStatus"
          />
          <div class="progress-info">
            <span>{{ currentMessage }}</span>
            <span v-if="currentStats.scraped > 0">
              已采集: {{ currentStats.scraped }} 篇
            </span>
          </div>
        </div>
      </div>
    </n-card>

    <!-- 左右布局：日志 + 历史 -->
    <div class="split-layout">
      <!-- 左侧：实时日志 -->
      <n-card class="log-card" size="small" title="实时日志">
        <template #header-extra>
          <n-space>
            <n-tag 
              :type="logFilter === 'all' ? 'primary' : 'default'" 
              size="small" 
              :checked="logFilter === 'all'"
              checkable
              @update:checked="logFilter = 'all'"
            >全部</n-tag>
            <n-tag 
              :type="logFilter === 'info' ? 'info' : 'default'" 
              size="small"
              :checked="logFilter === 'info'"
              checkable
              @update:checked="logFilter = 'info'"
            >信息</n-tag>
            <n-tag 
              :type="logFilter === 'success' ? 'success' : 'default'" 
              size="small"
              :checked="logFilter === 'success'"
              checkable
              @update:checked="logFilter = 'success'"
            >成功</n-tag>
            <n-tag 
              :type="logFilter === 'error' ? 'error' : 'default'" 
              size="small"
              :checked="logFilter === 'error'"
              checkable
              @update:checked="logFilter = 'error'"
            >错误</n-tag>
            <n-button size="tiny" @click="clearLogs">清空</n-button>
          </n-space>
        </template>
        
        <n-scrollbar ref="logScrollbarRef" class="log-scroll">
          <div class="log-container" ref="logContainerRef">
            <div 
              v-for="log in displayLogs" 
              :key="log.id" 
              :class="['log-line', `log-${log.type}`]"
            >
              <span class="log-time">{{ log.time }}</span>
              <n-tag :type="getLogTagType(log.type)" size="tiny" class="log-level">{{ log.level }}</n-tag>
              <span class="log-message">{{ log.message }}</span>
            </div>
            <div v-if="displayLogs.length === 0" class="log-empty">
              {{ isRunning ? '等待日志输出...' : '点击"开始采集"启动爬虫' }}
            </div>
          </div>
        </n-scrollbar>
      </n-card>

      <!-- 右侧：运行历史 -->
      <n-card class="history-card" size="small" title="运行历史">
        <template #header-extra>
          <n-tag type="info" size="small">最近20条</n-tag>
        </template>
        
        <n-scrollbar class="history-scroll">
          <n-timeline class="history-timeline">
            <n-timeline-item 
              v-for="record in crawlHistory" 
              :key="record.id"
              :type="getHistoryType(record.status)"
            >
              <div class="history-item">
                <div class="history-header">
                  <span class="history-source">{{ record.source }}</span>
                  <n-tag :type="getStatusType(record.status)" size="tiny">
                    {{ getStatusText(record.status) }}
                  </n-tag>
                </div>
                <div class="history-stats">
                  <span>采集: {{ record.new_count || 0 }} 篇</span>
                  <span v-if="record.error_count > 0" class="error-count">错误: {{ record.error_count }}</span>
                </div>
                <div class="history-time">
                  {{ formatTime(record.start_time) }}
                  <span v-if="record.end_time">~ {{ formatDuration(record.start_time, record.end_time) }}</span>
                </div>
                <div v-if="record.message" class="history-message">{{ record.message }}</div>
              </div>
            </n-timeline-item>
            
            <n-timeline-item 
              v-if="crawlHistory.length === 0"
              type="default"
            >
              <div class="history-empty">暂无运行记录</div>
            </n-timeline-item>
          </n-timeline>
        </n-scrollbar>
      </n-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import { Icon } from '@iconify/vue';
import { fetchSpiders, startSpider, getSpiderStatus, stopSpiderTask } from '@/service/api/spider';
import { get } from '@/service/request';

const IconifyIcon = Icon;

// ============ 参数配置 ============
const articleCount = ref(5);
const delaySeconds = ref(1);
const selectedSource = ref('chinanews');
const sourceOptions = ref([{ label: '中国新闻网', value: 'chinanews' }]);

// ============ 状态管理 ============
const starting = ref(false);
const stopping = ref(false);
const loadingHistory = ref(false);
const spiderLogs = ref<Array<{
  id: number;
  time: string;
  level: string;
  type: 'info' | 'success' | 'error' | 'warning';
  message: string;
}>>([]);
const crawlHistory = ref<Array<any>>([]);
const currentTaskId = ref<string>('');
const progress = ref(0);
const progressStatus = ref<'success' | 'error' | 'warning' | 'default'>('default');
const currentMessage = ref('');
const logFilter = ref<'all' | 'info' | 'success' | 'error'>('all');
const logScrollbarRef = ref<any>(null);
const logContainerRef = ref<HTMLElement | null>(null);
const hasTaskEnded = ref(false);

// 使用本地状态管理运行状态，不依赖 store
const runningTaskIds = ref<Set<string>>(new Set());

// 当前运行统计
const currentStats = ref({
  scraped: 0,
});

// 日志ID计数器
let logIdCounter = 0;

// ============ 计算属性 ============
const isRunning = computed(() => {
  return currentTaskId.value && runningTaskIds.value.has(currentTaskId.value);
});

// 优化：使用缓存避免重复过滤
const displayLogs = computed(() => {
  if (logFilter.value === 'all') return spiderLogs.value;
  return spiderLogs.value.filter(log => {
    if (logFilter.value === 'error') {
      return log.type === 'error' || log.type === 'warning';
    }
    return log.type === logFilter.value;
  });
});

// ============ 方法 ============
function getLogTagType(type: string) {
  const map: Record<string, any> = { info: 'default', success: 'success', error: 'error', warning: 'warning' };
  return map[type] || 'default';
}

function getHistoryType(status: string) {
  const map: Record<string, any> = { success: 'success', failed: 'error', running: 'info', stopped: 'warning' };
  return map[status] || 'default';
}

function getStatusType(status: string) {
  const map: Record<string, any> = { success: 'success', failed: 'error', running: 'info', stopped: 'warning' };
  return map[status] || 'default';
}

function getStatusText(status: string) {
  const map: Record<string, string> = { success: '成功', failed: '失败', running: '运行中', stopped: '已停止' };
  return map[status] || status;
}

function formatTime(timeStr: string) {
  if (!timeStr) return '-';
  const date = new Date(timeStr);
  return date.toLocaleString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
}

function formatDuration(start: string, end: string) {
  if (!start || !end) return '';
  const diff = new Date(end).getTime() - new Date(start).getTime();
  const seconds = Math.floor(diff / 1000);
  if (seconds < 60) return `${seconds}秒`;
  const minutes = Math.floor(seconds / 60);
  return `${minutes}分钟`;
}

// 优化：使用 requestAnimationFrame 批量处理滚动
let scrollRafId: number | null = null;

function scheduleScroll() {
  if (scrollRafId !== null) return;
  scrollRafId = requestAnimationFrame(() => {
    scrollRafId = null;
    if (logScrollbarRef.value) {
      const container = logScrollbarRef.value.$el.querySelector('.n-scrollbar-container');
      if (container) {
        container.scrollTop = container.scrollHeight;
      }
    }
  });
}

function addLog(message: string, type: 'info' | 'success' | 'error' | 'warning' = 'info') {
  const now = new Date();
  const timeStr = now.toLocaleTimeString('zh-CN', { hour12: false });
  const levelMap = { info: 'INFO', success: 'SUCCESS', error: 'ERROR', warning: 'WARN' };
  
  logIdCounter++;
  spiderLogs.value.push({
    id: logIdCounter,
    time: timeStr,
    level: levelMap[type],
    type,
    message
  });
  
  // 限制日志数量，避免内存泄漏
  if (spiderLogs.value.length > 500) {
    spiderLogs.value = spiderLogs.value.slice(-400);
  }
  
  // 使用 RAF 优化滚动性能
  scheduleScroll();
}

function clearLogs() {
  spiderLogs.value = [];
  logIdCounter = 0;
}

async function refreshHistory() {
  if (loadingHistory.value) return;
  loadingHistory.value = true;
  try {
    const res = await get('/spiders/history');
    if (res.data) {
      crawlHistory.value = res.data;
    }
  } catch (error) {
    console.error('获取历史失败:', error);
  } finally {
    loadingHistory.value = false;
  }
}

// ============ 爬虫控制 ============
async function handleStartSpider() {
  if (isRunning.value || starting.value) return;
  
  starting.value = true;
  hasTaskEnded.value = false;
  spiderLogs.value = [];
  currentStats.value.scraped = 0;
  logIdCounter = 0;
  
  addLog(`🚀 启动爬虫 - ${articleCount.value}篇文章，延迟${delaySeconds.value}秒`, 'info');
  
  try {
    const { data } = await startSpider(selectedSource.value, articleCount.value, delaySeconds.value);
    
    if (data?.task_id) {
      currentTaskId.value = data.task_id;
      progress.value = 0;
      progressStatus.value = 'default';
      currentMessage.value = '正在初始化...';
      
      // 使用本地 Set 管理运行状态
      runningTaskIds.value.add(data.task_id);
      
      addLog('✅ 爬虫启动成功', 'success');
      startPolling();
      
      // 延迟刷新历史
      setTimeout(refreshHistory, 2000);
    } else {
      addLog('❌ 启动失败：未获取到任务ID', 'error');
    }
  } catch (error: any) {
    addLog(`❌ 启动失败: ${error.message || '未知错误'}`, 'error');
    console.error('启动爬虫错误:', error);
  } finally {
    starting.value = false;
  }
}

async function handleStopSpider() {
  if (!currentTaskId.value || stopping.value) return;
  
  stopping.value = true;
  addLog('⏹️ 正在停止爬虫...', 'warning');
  
  try {
    await stopSpiderTask(currentTaskId.value);
    runningTaskIds.value.delete(currentTaskId.value);
    hasTaskEnded.value = true;
    progress.value = 100;
    addLog('✋ 爬虫已停止', 'warning');
    
    // 停止轮询
    stopPolling();
    
    setTimeout(refreshHistory, 1000);
  } catch (error: any) {
    addLog(`❌ 停止失败: ${error.message || '未知错误'}`, 'error');
    console.error('停止爬虫错误:', error);
  } finally {
    stopping.value = false;
  }
}

// ============ 轮询控制 ============
let pollInterval: ReturnType<typeof setInterval> | null = null;
let pollCount = 0;
const MAX_POLL_COUNT = 240; // 最多轮询240次 (6分钟 @ 1.5秒间隔)

function stopPolling() {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
  pollCount = 0;
}

function startPolling() {
  stopPolling();
  pollCount = 0;
  
  pollInterval = setInterval(async () => {
    if (!currentTaskId.value) {
      stopPolling();
      return;
    }
    
    pollCount++;
    
    // 防止无限轮询
    if (pollCount > MAX_POLL_COUNT) {
      console.warn('轮询次数超过上限，自动停止');
      addLog('⚠️ 监控超时，请手动刷新状态', 'warning');
      stopPolling();
      runningTaskIds.value.delete(currentTaskId.value);
      hasTaskEnded.value = true;
      return;
    }
    
    try {
      const res = await getSpiderStatus(currentTaskId.value);
      if (res.data) {
        const status = res.data;
        progress.value = status.progress || 0;
        currentMessage.value = status.message || '';
        
        if (status.scraped !== undefined) {
          currentStats.value.scraped = status.scraped;
        }
        
        const msg = status.message || '';
        // 只在状态变化时添加日志，避免刷屏
        if (msg && msg !== currentMessage.value) {
          if (msg.includes('完成') || msg.includes('成功')) {
            addLog(`✅ ${msg}`, 'success');
            progressStatus.value = 'success';
          } else if (msg.includes('失败') || msg.includes('错误')) {
            addLog(`❌ ${msg}`, 'error');
            progressStatus.value = 'error';
          }
        }
        
        // 任务结束
        if (['completed', 'failed', 'stopped'].includes(status.status)) {
          stopPolling();
          runningTaskIds.value.delete(currentTaskId.value);
          hasTaskEnded.value = true;
          
          if (status.status === 'completed') {
            progress.value = 100;
            progressStatus.value = 'success';
            addLog('🎉 采集任务完成', 'success');
          } else if (status.status === 'failed') {
            progressStatus.value = 'error';
          }
          
          setTimeout(refreshHistory, 1000);
        }
      }
    } catch (error: any) {
      // 网络错误时减少日志输出
      if (pollCount % 5 === 0) {
        console.error('获取状态失败:', error.message);
      }
    }
  }, 2000); // 增加到2秒间隔，减轻服务器压力
}

async function loadSpiders() {
  try {
    const { data } = await fetchSpiders();
    if (data) {
      sourceOptions.value = data.map((s: any) => ({
        label: s.source_name,
        value: s.name
      }));
      if (data.length > 0 && !selectedSource.value) {
        selectedSource.value = data[0].name;
      }
    }
  } catch (error) {
    console.error('获取爬虫列表失败:', error);
  }
}

// ============ 生命周期 ============
onMounted(() => {
  loadSpiders();
  refreshHistory();
});

onUnmounted(() => {
  stopPolling();
  if (scrollRafId !== null) {
    cancelAnimationFrame(scrollRafId);
  }
});
</script>

<style scoped>
.spider-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: calc(100vh - 120px);
  min-height: 600px;
}

.control-card {
  flex-shrink: 0;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.card-header .title {
  font-size: 16px;
  font-weight: 500;
}

.control-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-row {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  align-items: flex-end;
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-item label {
  font-size: 13px;
  color: #666;
}

.action-row {
  display: flex;
  gap: 12px;
  align-items: center;
}

.progress-area {
  margin-top: 8px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 13px;
  color: #666;
}

.split-layout {
  display: flex;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

.log-card, .history-card {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.log-card :deep(.n-card__content),
.history-card :deep(.n-card__content) {
  flex: 1;
  min-height: 0;
  padding: 12px;
}

.log-scroll, .history-scroll {
  height: 100%;
}

.log-container {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.5;
  padding: 4px;
}

.log-line {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 2px 0;
  border-bottom: 1px solid #f0f0f0;
}

.log-time {
  color: #999;
  min-width: 64px;
  flex-shrink: 0;
}

.log-level {
  min-width: 50px;
  text-align: center;
  flex-shrink: 0;
}

.log-message {
  flex: 1;
  word-break: break-all;
  white-space: pre-wrap;
}

.log-info .log-message { color: #333; }
.log-success .log-message { color: #18a058; }
.log-error .log-message { color: #d03050; }
.log-warning .log-message { color: #f0a020; }

.log-empty, .history-empty {
  text-align: center;
  color: #999;
  padding: 40px 0;
  font-size: 14px;
}

.history-timeline {
  padding: 8px;
}

.history-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.history-source {
  font-weight: 500;
  font-size: 14px;
}

.history-stats {
  display: flex;
  gap: 12px;
  font-size: 13px;
  color: #666;
}

.error-count {
  color: #d03050;
}

.history-time {
  font-size: 12px;
  color: #999;
}

.history-message {
  font-size: 12px;
  color: #666;
  background: #f5f5f5;
  padding: 4px 8px;
  border-radius: 4px;
  margin-top: 4px;
}

.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@media (max-width: 900px) {
  .split-layout {
    flex-direction: column;
  }
  
  .form-row {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
