import request from './request'

// 获取文章列表
export function getArticles(params) {
  return request.get('/articles', { params })
}

// 获取文章详情
export function getArticle(id) {
  return request.get(`/articles/${id}`)
}
