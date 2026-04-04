<template>
  <div class="bg-white rounded-lg p-6 flex items-center gap-4 card-shadow hover:shadow-lg transition-shadow cursor-pointer" @click="handleClick">
    <div :class="['w-14 h-14 rounded-lg flex items-center justify-center text-white text-2xl', color]">
      <iconify-icon :icon="icon" class="text-2xl" />
    </div>
    <div class="flex-1">
      <div class="text-gray-500 text-sm mb-1">{{ title }}</div>
      <div class="flex items-baseline gap-2">
        <div class="text-2xl font-bold text-gray-800">{{ formatValue(displayValue) }}</div>
        <div v-if="showChange" :class="['text-xs font-medium flex items-center', changeType === 'up' ? 'text-green-500' : changeType === 'down' ? 'text-red-500' : 'text-gray-400']">
          <iconify-icon :icon="changeIcon" class="mr-0.5" />
          {{ Math.abs(changePercent).toFixed(1) }}%
        </div>
      </div>
      <div v-if="subtitle" class="text-xs text-gray-400 mt-1">{{ subtitle }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { Icon as IconifyIcon } from '@iconify/vue';

interface Props {
  title: string;
  value: number;
  yesterdayValue?: number;  // 昨日数值，用于计算真实涨幅
  icon: string;
  color: string;
  subtitle?: string;
  // 兼容旧的props
  change?: number;
  changeType?: 'up' | 'down' | 'flat';
}

const props = defineProps<Props>();
const emit = defineEmits(['click']);

// 计算真实的涨幅百分比
const changePercent = computed(() => {
  // 如果传了昨日数值，计算真实涨幅
  if (props.yesterdayValue !== undefined && props.yesterdayValue > 0) {
    return ((props.value - props.yesterdayValue) / props.yesterdayValue) * 100;
  }
  // 否则使用传入的change值
  return props.change || 0;
});

// 变化方向
const changeType = computed(() => {
  const percent = changePercent.value;
  if (percent > 0.01) return 'up';
  if (percent < -0.01) return 'down';
  return 'flat';
});

// 是否显示变化
const showChange = computed(() => {
  return props.change !== undefined || props.yesterdayValue !== undefined;
});

// 变化图标
const changeIcon = computed(() => {
  const map = {
    up: 'ep:arrow-up',
    down: 'ep:arrow-down',
    flat: 'ep:minus'
  };
  return map[changeType.value];
});

// 显示值
const displayValue = computed(() => props.value ?? 0);

function formatValue(val: number): string {
  if (val >= 10000) {
    return (val / 10000).toFixed(1) + '万';
  }
  return String(val);
}

function handleClick() {
  emit('click');
}
</script>

<style scoped>
.card-shadow {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}
</style>
