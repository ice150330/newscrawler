import { debounce as _debounce } from 'lodash-es';
import type { DebouncedFunc } from 'lodash-es';

/**
 * 数字格式化
 * 超过10000显示为"x万"
 * @param val - 需要格式化的数字
 * @returns 格式化后的字符串
 */
export function formatNumber(val: number): string {
  if (val >= 10000) {
    return `${(val / 10000).toFixed(1)}万`;
  }
  return String(val);
}

/**
 * 防抖函数
 * @param fn - 需要防抖的函数
 * @param delay - 延迟时间（毫秒）
 * @returns 防抖后的函数
 */
export function debounce<T extends (...args: any[]) => any>(
  fn: T,
  delay: number
): DebouncedFunc<T> {
  return _debounce(fn, delay);
}

/**
 * 情感标签信息
 */
export interface SentimentInfo {
  label: string;
  value: string;
  color: string;
  type: 'success' | 'warning' | 'error';
}

/**
 * 情感标签映射
 */
const sentimentMap: Record<string, SentimentInfo> = {
  positive: {
    label: '正面',
    value: 'positive',
    color: '#18a058',
    type: 'success'
  },
  neutral: {
    label: '中性',
    value: 'neutral',
    color: '#f0a020',
    type: 'warning'
  },
  negative: {
    label: '负面',
    value: 'negative',
    color: '#d03050',
    type: 'error'
  }
};

/**
 * 获取情感标签信息
 * @param label - 情感标签字符串
 * @returns 情感标签信息对象
 */
export function getSentimentInfo(label?: string): SentimentInfo {
  if (!label) {
    return sentimentMap.neutral;
  }
  
  const normalizedLabel = label.toLowerCase().trim();
  
  // 处理英文标签
  if (sentimentMap[normalizedLabel]) {
    return sentimentMap[normalizedLabel];
  }
  
  // 处理中文标签
  const chineseMap: Record<string, string> = {
    '正面': 'positive',
    '积极': 'positive',
    '中性': 'neutral',
    '中立': 'neutral',
    '负面': 'negative',
    '消极': 'negative'
  };
  
  const mappedKey = chineseMap[normalizedLabel];
  if (mappedKey && sentimentMap[mappedKey]) {
    return sentimentMap[mappedKey];
  }
  
  return sentimentMap.neutral;
}
