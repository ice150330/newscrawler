<template>
  <div class="bg-white rounded-lg p-6 flex items-center gap-4 card-shadow hover:shadow-lg transition-shadow">
    <div :class="['w-14 h-14 rounded-lg flex items-center justify-center text-white text-2xl', color]">
      <iconify-icon :icon="icon" class="text-2xl" />
    </div>
    <div class="flex-1">
      <div class="text-gray-500 text-sm mb-1">{{ title }}</div>
      <div class="flex items-baseline gap-2">
        <div class="text-2xl font-bold text-gray-800">{{ formatValue(value) }}</div>
        <div v-if="change !== undefined" :class="['text-xs font-medium', changeType === 'up' ? 'text-green-500' : 'text-red-500']">
          {{ changeType === 'up' ? '↑' : '↓' }}{{ Math.abs(change).toFixed(1) }}%
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { Icon as IconifyIcon } from '@iconify/vue';

interface Props {
  title: string;
  value: number | string;
  icon: string;
  color: string;
  change?: number;      // 变化值
  changeType?: 'up' | 'down';  // 变化方向
}

defineProps<Props>();

function formatValue(val: number | string): string {
  if (typeof val === 'number' && val >= 10000) {
    return (val / 10000).toFixed(1) + '万';
  }
  return String(val);
}
</script>
