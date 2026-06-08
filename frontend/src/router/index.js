import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../views/Layout.vue'

const routes = [
  {
    path: '/',
    name: 'Layout',
    component: Layout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '全景复盘首页' }
      },
      {
        path: 'market',
        name: 'MarketMood',
        component: () => import('../views/MarketMood.vue'),
        meta: { title: '市场情绪全景看板' }
      },
      {
        path: 'board',
        name: 'BoardHierarchy',
        component: () => import('../views/BoardHierarchy.vue'),
        meta: { title: '连板梯队全景表' }
      },
      {
        path: 'broken',
        name: 'BrokenBoard',
        component: () => import('../views/BrokenBoard.vue'),
        meta: { title: '炸板全分类复盘' }
      },
      {
        path: 'sector',
        name: 'SectorRotation',
        component: () => import('../views/SectorRotation.vue'),
        meta: { title: '题材板块轮动复盘' }
      },
      {
        path: 'dragon-tiger',
        name: 'DragonTiger',
        component: () => import('../views/DragonTiger.vue'),
        meta: { title: '龙虎榜打板专项复盘' }
      },
      {
        path: 'template',
        name: 'CustomTemplate',
        component: () => import('../views/CustomTemplate.vue'),
        meta: { title: '自定义复盘模板' }
      },
      {
        path: 'trading',
        name: 'TradingReview',
        component: () => import('../views/TradingReview.vue'),
        meta: { title: '个人交易量化复盘' }
      },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
