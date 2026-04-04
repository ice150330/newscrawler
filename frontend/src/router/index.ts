import { createRouter, createWebHistory } from 'vue-router';
import type { RouteRecordRaw } from 'vue-router';
import Layout from '@/layouts/default.vue';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: Layout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/index.vue'),
        meta: { title: '数据大屏', icon: 'ep:dashboard', keepAlive: true }
      },
      {
        path: 'articles',
        name: 'Articles',
        component: () => import('@/views/articles/index.vue'),
        meta: { title: '文章列表', icon: 'ep:document', keepAlive: true }
      },
      {
        path: 'articles/:id',
        name: 'ArticleDetail',
        component: () => import('@/views/articles/detail.vue'),
        meta: { title: '文章详情', hideInMenu: true }
      },
      {
        path: 'spiders',
        name: 'Spiders',
        component: () => import('@/views/spiders/index.vue'),
        meta: { title: '爬虫管理', icon: 'ep:circle-check', keepAlive: true }
      },
      {
        path: 'analysis',
        name: 'Analysis',
        component: () => import('@/views/analysis/index.vue'),
        meta: { title: '舆情分析', icon: 'ep:trend-charts', keepAlive: true }
      },
      {
        path: 'mining',
        name: 'Mining',
        component: () => import('@/views/mining/index.vue'),
        meta: { title: '深度洞察', icon: 'ep:data-analysis', keepAlive: true }
      }
    ]
  },
  {
    path: '/404',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '页面不存在', hideInMenu: true }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/404'
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
