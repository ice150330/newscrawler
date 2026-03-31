import { shallowRef, type Ref } from 'vue';
import * as echarts from 'echarts';
import type { ECharts, EChartsOption } from 'echarts';
import { useResizeObserver } from '@vueuse/core';

/**
 * ECharts 图表组合式函数
 * 封装图表初始化和响应式调整逻辑
 * @param chartRef - 图表容器的 DOM 引用
 * @returns 图表实例和初始化函数
 */
export function useChart(chartRef: Ref<HTMLDivElement | null>) {
  const chart = shallowRef<ECharts | null>(null);

  /**
   * 初始化图表
   * @param option - ECharts 配置选项
   */
  const initChart = (option: EChartsOption) => {
    if (!chartRef.value) return;
    chart.value = echarts.init(chartRef.value);
    chart.value.setOption(option);
    
    // 使用 VueUse 的 useResizeObserver 监听容器尺寸变化
    useResizeObserver(chartRef, () => {
      chart.value?.resize();
    });
  };

  return {
    chart,
    initChart
  };
}
