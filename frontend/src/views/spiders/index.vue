<template>
  <div class="spider-container">
    <!-- 顶部控制面板 - 参数配置 -->
    <n-card class="control-card" size="small">
      <template #header>
        <div class="card-header">
          <span class="title">🕷️ 爬虫任务配置</span>
          <n-tag :type="statusType" size="small">
            <template #icon>
              <iconify-icon :icon="statusIcon" :class="{ 'animate-spin': isRunning }" />
            </template>
            {{ statusText }}
          </n-tag>
        </div>
      </template>

      <div class="control-form">
        <!-- 参数选择 - 三列布局 -->
        <div class="form-grid">
          <div class="form-item">
            <label>新闻源 <span class="required">*</span></label>
            <n-select
              v-model:value="selectedSource"
              :options="sourceOptions"
              :disabled="isRunning"
              placeholder="选择新闻源"
              style="width: 100%"
            />
          </div>
          
          <div class="form-item">
            <label>采集数量 <span class="required">*</span></label>
            <n-input-number
              v-model:value="articleCount"
              :min="1"
              :max="100"
              :disabled="isRunning"
              style="width: 100%"
            >
              <template #suffix>篇</template>
            </n-input-number>
            <div class="form-hint">单次最多采集100篇</div>
          </div>
          
          <div class="form-item">
            <label>请求延迟</label>
            <n-input-number
              v-model:value="delaySeconds"
              :min="0"
              :max="10"
              :disabled="isRunning"
              style="width: 100%"
            >
              <template #suffix>秒</template>
            </n-input-number>
            <div class="form-hint">建议1-3秒，避免被封</div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-row">
          <n-button
            v-if="!isRunning"
            type="primary"
            size="large"
            :loading="starting"
            :disabled="!selectedSource"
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

        <!-- 进度显示区域 -->
        <div v-if="isRunning || hasTaskEnded" class="progress-area">
          <div class="progress-header">
            <span class="progress-title">任务进度</span>
            <span class="progress-detail">
              {{ currentStats.scraped }}/{{ currentStats.target }} 篇 
              <span v-if="currentStats.speed > 0">({{ currentStats.speed }}篇/分钟)</span>
            </span>
          </div>
          
          <n-progress
            type="line"
            :percentage="Math.round(progress)"
            :indicator-placement="'inside'"
            :processing="isRunning"
            :status="progressStatus"
            :height="20"
          />
          
          <div class="progress-info">
            <n-space>
              <n-tag size="small" :type="progressStatus">
                {{ currentMessage }}
              </n-tag>
              <n-tag v-if="currentStats.eta" size="small" type="info">
                预计剩余: {{ currentStats.eta }}
              </n-tag>
              <n-tag v-if="currentStats.elapsed > 0" size="small">
                已运行: {{ formatElapsed(currentStats.elapsed) }}
              </n-tag>
            </n-space>
          </div>
        </div>
      </div>
    </n-card>

    <!-- 左右布局：实时日志 + 运行历史 -->
    <div class="split-layout">
      <!-- 左侧：实时日志 -->
      <n-card class="log-card" size="small" title="📋 实时日志">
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
              <span class="log-time">{{ formatLogTime(log.time) }}</span>
              <n-tag :type="getLogTagType(log.type)" size="tiny" class="log-level">
                {{ log.level }}
              </n-tag>
              <span class="log-message">{{ log.message }}</span>
            </div>
            <div v-if="displayLogs.length === 0" class="log-empty">
              <n-empty 
                :description="isRunning ? '等待日志输出...' : '点击"开始采集"启动爬虫任务'" 
                size="small"
              />
            </div>
          </div>
        </n-scrollbar>
      </n-card>

      <!-- 右侧：运行历史 -->
      <n-card class="history-card" size="small" title="📚 运行历史">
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
                  <span v-if="record.error_count > 0" class="error-count">
                    错误: {{ record.error_count }}
                  </span>
                </div>
                <div class="history-time">
                  {{ formatTime(record.start_time) }}
                  <span v-if="record.end_time">
                    ~ {{ formatDuration(record.start_time, record.end_time) }}
                  </span>
                </div>
                <div v-if="record.message" class="history-message">
                  {{ record.message }}
                </div>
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
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import { Icon } from '@iconify/vue';
import { useMessage } from 'naive-ui';
import { 
  fetchSpiders, 
  startSpider, 
  getSpiderStatus, 
  getSpiderLogs,
  stopSpiderTask,
  type SpiderLogEntry,
  type SpiderStatus
} from '@/service/api/spider';

const IconifyIcon = Icon;
const message = useMessage();

// ============ 参数配置 ============
const articleCount = ref(10);
const delaySeconds = ref(1);
const selectedSource = ref('');
const sourceOptions = ref([{ label: '中国新闻网', value: 'chinanews' }]);

// ============ 状态管理 ============
const starting = ref(false);
const stopping = ref(false);
const loadingHistory = ref(false);
const spiderLogs = ref<Array<SpiderLogEntry & { id: number }>>([]);
const crawlHistory = ref<Array<any>>([]);
const currentTaskId = ref<string>('');
const progress = ref(0);
const progressStatus = ref<'success' | 'error' | 'warning' | 'default'>('default');
const currentMessage = ref('准备就绪');
const logFilter = ref<'all' | 'info' | 'success' | 'error'>('all');
const logScrollbarRef = ref<any>(null);
const hasTaskEnded = ref(false);

// 当前运行统计
const currentStats = ref({
  scraped: 0,
  target: 0,
  errors: 0,
  speed: 0,
  eta: '',
  elapsed: 0,
});

// 运行状态
const isRunning = ref(false);

// 日志ID计数器
let logIdCounter = 0;

// ============ 计算属性 ============
const statusType = computed(() => {
  if (isRunning.value) return 'success';
  if (hasTaskEnded.value) return progressStatus.value === 'error' ? 'error' : 'default';
  return 'default';
});

const statusIcon = computed(() => {
  if (isRunning.value) return 'ep:loading';
  if (hasTaskEnded.value) return progressStatus.value === 'error' ? 'ep:circle-close' : 'ep:circle-check';
  return 'ep:circle-check';
});

const statusText = computed(() => {
  if (isRunning.value) return '运行中';
  if (hasTaskEnded.value) return '已完成';
  return '就绪';
});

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
  const map: Record<string, any> = { 
    info: 'default', 
    success: 'success', 
    error: 'error', 
    warning: 'warning' 
  };
  return map[type] || 'default';
}

function getHistoryType(status: string) {
  const map: Record<string, any> = { 
    success: 'success', 
    failed: 'error', 
    running: 'info', 
    stopped: 'warning',
    completed: 'success',
    timeout: 'warning'
  };
  return map[status] || 'default';
}

function getStatusType(status: string) {
  const map: Record<string, any> = { 
    success: 'success', 
    failed: 'error', 
    running: 'info', 
    stopped: 'warning',
    completed: 'success',
    timeout: 'warning'
  };
  return map[status] || 'default';
}

function getStatusText(status: string) {
  const map: Record<string, string> = { 
    success: '成功', 
    failed: '失败', 
    running: '运行中', 
    stopped: '已停止',
    completed: '完成',
    timeout: '超时'
  };
  return map[status] || status;
}

function formatTime(timeStr: string) {
  if (!timeStr) return '-';
  const date = new Date(timeStr);
  return date.toLocaleString('zh-CN', { 
    month: 'short', 
    day: 'numeric', 
    hour: '2-digit', 
    minute: '2-digit' 
  });
}

function formatLogTime(timeStr: string) {
  if (!timeStr) return '--:--:--';
  const date = new Date(timeStr);
  return date.toLocaleTimeString('zh-CN', { hour12: false });
}

function formatDuration(start: string, end: string) {
  if (!start || !end) return '';
  const diff = new Date(end).getTime() - new Date(start).getTime();
  const seconds = Math.floor(diff / 1000);
  if (seconds < 60) return `${seconds}秒`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}分钟`;
  const hours = Math.floor(minutes / 60);
  return `${hours}小时${minutes % 60}分钟`;
}

function formatElapsed(seconds: number) {
  if (seconds < 60) return `${seconds}秒`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}分钟`;
  const hours = Math.floor(minutes / 60);
  return `${hours}小时${minutes % 60}分钟`;
}

function addLog(log: SpiderLogEntry) {
  logIdCounter++;
  spiderLogs.value.push({ ...log, id: logIdCounter });
  
  // 限制日志数量
  if (spiderLogs.value.length > 500) {
    spiderLogs.value = spiderLogs.value.slice(-400);
  }
  
  // 自动滚动到底部
  setTimeout(() => {
    if (logScrollbarRef.value) {
      const container = logScrollbarRef.value.$el.querySelector('.n-scrollbar-container');
      if (container) {
        container.scrollTop = container.scrollHeight;
      }
    }
  }, 10);
}

function clearLogs() {
  spiderLogs.value = [];
  logIdCounter = 0;
}

async function refreshHistory() {
  if (loadingHistory.value) return;
  loadingHistory.value = true;
  try {
    const res = await fetchSpiders();
    if (res.data) {
      // 更新新闻源列表
      sourceOptions.value = res.data.map((s: any) => ({
        label: s.source_name,
        value: s.name
      }));
    }
    
    // 获取历史记录
    const historyRes = await fetch('/api/spiders/history').then(r => r.json());
    if (historyRes.data) {
      crawlHistory.value = historyRes.data;
    }
  } catch (error) {
    console.error('刷新失败:', error);
  } finally {
    loadingHistory.value = false;
  }
}

// ============ 爬虫控制 ============
async function handleStartSpider() {
  if (isRunning.value || starting.value) return;
  
  if (!selectedSource.value) {
    message.warning('请先选择新闻源');
    return;
  }
  
  starting.value = true;
  hasTaskEnded.value = false;
  spiderLogs.value = [];
  logIdCounter = 0;
  
  // 重置统计
  currentStats.value = {
    scraped: 0,
    target: articleCount.value,
    errors: 0,
    speed: 0,
    eta: '',
    elapsed: 0,
  };
  
  try {
    const { data } = await startSpider(
      selectedSource.value, 
      articleCount.value, 
      delaySeconds.value
    );
    
    if (data?.task_id) {
      currentTaskId.value = data.task_id;
      progress.value = 0;
      progressStatus.value = 'default';
      currentMessage.value = '正在启动...';
      
      isRunning.value = true;
      
      message.success('爬虫启动成功');
      startPolling();
      
      // 延迟刷新历史
      setTimeout(refreshHistory, 2000);
    } else {
      message.error('启动失败：未获取到任务ID');
    }
  } catch (error: any) {
    message.error(`启动失败: ${error.message || '未知错误'}`);
    console.error('启动爬虫错误:', error);
  } finally {
    starting.value = false;
  }
}

async function handleStopSpider() {
  if (!currentTaskId.value || stopping.value) return;
  
  stopping.value = true;
  
  try {
    await stopSpiderTask(currentTaskId.value);
    message.info('爬虫已停止');
    
    isRunning.value = false;
    hasTaskEnded.value = true;
    progress.value = 0;
    progressStatus.value = 'warning';
    currentMessage.value = '已停止';
    
    stopPolling();
    
    setTimeout(refreshHistory, 1000);
  } catch (error: any) {
    message.error(`停止失败: ${error.message || '未知错误'}`);
  } finally {
    stopping.value = false;
  }
}

// ============ 轮询控制 ============
let pollInterval: ReturnType<typeof setInterval> | null = null;
let logOffset = 0;

function stopPolling() {
  if (pollInterval) {
    clearInterval(pollInterval);
    pollInterval = null;
  }
}

async function fetchLogs(taskId: string) {
  try {
    const res = await getSpiderLogs(taskId, logOffset, 50);
    if (res.data?.logs?.length) {
      const newLogs = res.data.logs;
      newLogs.forEach(log => addLog(log));
      logOffset += newLogs.length;
    }
  } catch (error) {
    // 静默失败，继续轮询状态
  }
}

function startPolling() {
  stopPolling();
  logOffset = 0;
  
  // 立即获取一次日志
  if (currentTaskId.value) {
    fetchLogs(currentTaskId.value);
  }
  
  pollInterval = setInterval(async () => {
    if (!currentTaskId.value) {
      stopPolling();
      return;
    }
    
    try {
      // 并行获取状态和日志
      const [statusRes] = await Promise.all([
        getSpiderStatus(currentTaskId.value),
        fetchLogs(currentTaskId.value),
      ]);
      
      if (statusRes.data) {
        const status: SpiderStatus = statusRes.data;
        
        // 更新进度
        progress.value = status.progress || 0;
        currentMessage.value = status.message || '';
        
        // 更新统计
        currentStats.value = {
          scraped: status.scraped || 0,
          target: status.target_count || articleCount.value,
          errors: status.errors || 0,
          speed: status.speed || 0,
          eta: status.eta || '',
          elapsed: status.elapsed || 0,
        };
        
        // 更新进度条状态
        if (status.status === 'completed' || status.status === 'success') {
          progressStatus.value = 'success';
        } else if (status.status === 'failed') {
          progressStatus.value = 'error';
        } else if (status.status === 'stopped') {
          progressStatus.value = 'warning';
        }
        
        // 任务结束
        if (['completed', 'failed', 'stopped', 'timeout'].includes(status.status)) {
          isRunning.value = false;
          hasTaskEnded.value = true;
          stopPolling();
          
          // 最后再获取一次日志
          fetchLogs(currentTaskId.value);
          
          if (status.status === 'completed' || status.status === 'success') {
            message.success(`采集完成！共 ${status.scraped} 篇文章`);
          } else if (status.status === 'failed') {
            message.error('采集失败');
          }
          
          setTimeout(refreshHistory, 1000);
        }
      }
    } catch (error: any) {
      console.error('获取状态失败:', error.message);
    }
  }, 1500); // 1.5秒轮询一次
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

.form-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-item label {
  font-size: 13px;
  color: #666;
  font-weight: 500;
}

.form-item .required {
  color: #d03050;
}

.form-hint {
  font-size: 11px;
  color: #999;
}

.action-row {
  display: flex;
  gap: 12px;
  align-items: center;
  padding-top: 8px;
  border-top: 1px solid #f0f0f0;
}

.progress-area {
  margin-top: 8px;
  padding: 12px;
  background: #f8f8f8;
  border-radius: 8px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-title {
  font-size: 13px;
  font-weight: 500;
  color: #333;
}

.progress-detail {
  font-size: 12px;
  color: #666;
}

.progress-info {
  margin-top: 8px;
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
  line-height: 1.6;
  padding: 4px;
}

.log-line {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 4px 0;
  border-bottom: 1px solid #f5f5f5;
}

.log-line:hover {
  background: #f8f8f8;
}

.log-time {
  color: #999;
  min-width: 64px;
  flex-shrink: 0;
  font-size: 11px;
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
  color: #333;
}

.log-info .log-message { color: #333; }
.log-success .log-message { color: #18a058; }
.log-error .log-message { color: #d03050; }
.log-warning .log-message { color: #f0a020; }

.log-empty {
  padding: 40px 0;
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

.history-empty {
  text-align: center;
  color: #999;
  padding: 20px 0;
  font-size: 14px;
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
  
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
