<template>
  <n-card :title="title">
    <template #header-extra>
      <n-skeleton v-if="loading" width="100px" height="20px" />
      <slot v-else name="header-extra" />
    </template>
    
    <n-spin :show="loading">
      <div ref="chartRef" :style="{ height: height + 'px' }" />
    </n-spin>
  </n-card>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useChart } from '@/composables/useChart'
import type { EChartsOption } from 'echarts'

interface Props {
  title: string
  height?: number
  loading?: boolean
  option: EChartsOption
}

const props = withDefaults(defineProps<Props>(), {
  height: 288,
  loading: false
})

const chartRef = ref<HTMLDivElement | null>(null)
const { initChart } = useChart(chartRef)

// 初始化图表
watch(() => props.option, (newOption) => {
  if (newOption && !props.loading) {
    initChart(newOption)
  }
}, { immediate: true })
</script>
