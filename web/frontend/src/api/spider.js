import request from './request'

// 获取爬虫列表
export function getSpiders() {
  return request.get('/spiders')
}

// 启动爬虫
export function runSpider(name) {
  return request.post('/spiders/run', { spider: name })
}
