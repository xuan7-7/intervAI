import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Home', component: () => import('@/views/Home.vue') },
  { path: '/questions', name: 'Questions', component: () => import('@/views/Questions.vue') },
  { path: '/mock-interview', name: 'MockInterview', component: () => import('@/views/MockInterview.vue') },
  { path: '/reports', name: 'Reports', component: () => import('@/views/Reports.vue') },
  { path: '/help', name: 'Help', component: () => import('@/views/Help.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
