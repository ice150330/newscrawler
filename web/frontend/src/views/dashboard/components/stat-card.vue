<template>
  <div class="bg-white rounded-lg p-6 flex items-center gap-4 card-shadow hover:shadow-lg transition-shadow">
    <div :class="['w-14 h-14 rounded-lg flex items-center justify-center text-white text-2xl', color]">
      <iconify-icon :icon="icon" class="text-2xl" />
    </div>
    <div>
      <div class="text-gray-500 text-sm mb-1">{{ title }}</div>
      <div class="text-2xl font-bold text-gray-800">{{ formatValue(value) }}</div>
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
}

defineProps<Props>();

function formatValue(val: number | string): string {
  if (typeof val === 'number' && val >= 10000) {
    return (val / 10000).toFixed(1) + '万';
  }
  return String(val);
}
</script>
