import { onMounted, onUnmounted, computed, shallowRef, type Ref } from 'vue';
import * as echarts from 'echarts';
import type { ECharts, EChartsOption } from 'echarts';

export function useEcharts<T extends EChartsOption>(
  chartOption: () => T,
  domRef: Ref<HTMLElement | null>
) {
  const chartInstance = shallowRef<ECharts | null>(null);

  const isDark = computed(() => {
    // 从localStorage或系统偏好获取
    return localStorage.getItem('theme') === 'dark' || 
           window.matchMedia('(prefers-color-scheme: dark)').matches;
  });

  function initChart() {
    if (!domRef.value) return;
    
    const option = chartOption();
    const instance = echarts.init(domRef.value, isDark.value ? 'dark' : 'default');
    instance.setOption(option);
    chartInstance.value = instance;
  }

  function updateChart() {
    if (chartInstance.value) {
      const option = chartOption();
      chartInstance.value.setOption(option, true);
    }
  }

  function handleResize() {
    chartInstance.value?.resize();
  }

  function disposeChart() {
    chartInstance.value?.dispose();
    chartInstance.value = null;
  }

  onMounted(() => {
    initChart();
    window.addEventListener('resize', handleResize);
  });

  onUnmounted(() => {
    window.removeEventListener('resize', handleResize);
    disposeChart();
  });

  return {
    chartInstance,
    updateChart,
    handleResize
  };
}

// 简化的版本
export function useChart(domRef: Ref<HTMLElement | null>, option: EChartsOption) {
  const chart = shallowRef<ECharts | null>(null);

  onMounted(() => {
    if (domRef.value) {
      chart.value = echarts.init(domRef.value);
      chart.value.setOption(option);
      
      const resize = () => chart.value?.resize();
      window.addEventListener('resize', resize);
      
      onUnmounted(() => {
        window.removeEventListener('resize', resize);
        chart.value?.dispose();
      });
    }
  });

  return chart;
}
