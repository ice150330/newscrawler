import request from './request'

// 获取统计数据
export function getStats() {
  return request.get('/stats')
}

// 获取情感趋势
export function getSentimentTrend(days = 7) {
  return request.get('/sentiment/trend', { params: { days } })
}

// 获取热门关键词
export function getHotKeywords(days = 7) {
  return request.get('/keywords/hot', { params: { days } })
}
