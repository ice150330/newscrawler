import { createRouter, createWebHistory } from 'vue-router'
import { useAppStore } from '@/stores/app'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

// Layout
import MainLayout from '@/layouts/MainLayout.vue'

// Views
import Dashboard from '@/views/dashboard/index.vue'
import Articles from '@/views/articles/index.vue'
import ArticleDetail from '@/views/articles/detail.vue'
import Analysis from '@/views/analysis/index.vue'
import Spiders from '@/views/spiders/index.vue'

// 配置NProgress
NProgress.configure({ showSpinner: false })

const routes = [
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      {
        path: '/dashboard',
        name: 'Dashboard',
        component: Dashboard,
        meta: { title: '数据大屏', icon: 'DataLine' },
      },
      {
        path: '/articles',
        name: 'Articles',
        component: Articles,
        meta: { title: '文章列表', icon: 'Document' },
      },
      {
        path: '/articles/:id',
        name: 'ArticleDetail',
        component: ArticleDetail,
        meta: { title: '文章详情', hidden: true },
        props: true,
      },
      {
        path: '/analysis',
        name: 'Analysis',
        component: Analysis,
        meta: { title: '舆情分析', icon: 'TrendCharts' },
      },
      {
        path: '/spiders',
        name: 'Spiders',
        component: Spiders,
        meta: { title: '爬虫管理', icon: 'Cpu' },
      },
    ],
  },
  // 404
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// 路由守卫
router.beforeEach((to, from, next) => {
  NProgress.start()
  
  // 设置页面标题
  const appStore = useAppStore()
  if (to.meta.title) {
    appStore.setTitle(to.meta.title)
    document.title = `${to.meta.title} - 新闻舆情分析系统`
  }
  
  next()
})

router.afterEach(() => {
  NProgress.done()
})

export default router
