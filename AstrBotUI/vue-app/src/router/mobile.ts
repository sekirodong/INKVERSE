/**
 * 移动端路由配置
 */
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { requiresAuth: false, title: '登录 - 墨见浮生' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue'),
    meta: { requiresAuth: false, title: '注册 - 墨见浮生' },
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/AppMobile.vue'),
    meta: { requiresAuth: true, title: '墨见浮生' },
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/AppMobile.vue'),
    meta: { requiresAuth: true, title: '墨见浮生' },
  },
  {
    path: '/lingji',
    name: 'Lingji',
    component: () => import('../views/LingjiView.vue'),
    meta: { requiresAuth: true, title: '灵机阁 - 墨见浮生' },
  },
  {
    path: '/recharge',
    name: 'Recharge',
    component: () => import('../views/RechargeView.vue'),
    meta: { requiresAuth: true, title: '墨币充值 - 墨见浮生' },
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('../views/NotificationCenterView.vue'),
    meta: { requiresAuth: true, title: '通知中心 - 墨见浮生' },
  },
  {
    path: '/inquiry',
    name: 'Inquiry',
    component: () => import('../views/InquiryView.vue'),
    meta: { requiresAuth: true, title: '专项问卜 - 墨见浮生' },
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/ProfileView.vue'),
    meta: { requiresAuth: true, title: '藏经阁 - 墨见浮生' },
  },
  {
    path: '/soul-colorist',
    name: 'SoulColorist',
    component: () => import('../views/SoulColoristView.vue'),
    meta: { requiresAuth: true, title: '灵魂调色师 - 墨见浮生' },
  },
  {
    path: '/mbti',
    name: 'MBTI',
    component: () => import('../views/MBTIView.vue'),
    meta: { requiresAuth: true, title: 'MBTI灵魂骨架 - 墨见浮生' },
  },
  {
    path: '/peachblossom',
    name: 'PeachBlossom',
    component: () => import('../views/PeachBlossomView.vue'),
    meta: { requiresAuth: true, title: '桃花谭 - 墨见浮生' },
  },
  {
    path: '/peachblossom-match',
    name: 'PeachBlossomMatch',
    component: () => import('../views/PeachBlossomMatchView.vue'),
    meta: { requiresAuth: true, title: '桃花谭 · 寻缘 - 墨见浮生' },
  },
  {
    path: '/tarot',
    name: 'Tarot',
    component: () => import('../views/AetheriaView.vue'),
    meta: { requiresAuth: true, title: 'AETHERIA - 塔罗灵视' },
  },
  {
    path: '/nine-numbers',
    name: 'NineNumbers',
    component: () => import('../views/NineNumbersView.vue'),
    meta: { requiresAuth: true, title: '灵宫九数 - 墨见浮生' },
  },
  {
    path: '/bazi',
    name: 'Bazi',
    component: () => import('../views/BaziView.vue'),
    meta: { requiresAuth: true, title: '八字排盘 - 墨见浮生' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()

  if (to.meta.title) {
    document.title = to.meta.title as string
  }

  if (!authStore.isAuthenticated && !authStore.loading) {
    await authStore.checkAuth()
  }

  const requiresAuth = to.meta.requiresAuth !== false

  if (requiresAuth && !authStore.isAuthenticated) {
    next({
      name: 'Login',
      query: { redirect: to.fullPath },
    })
  } else if (!requiresAuth && authStore.isAuthenticated) {
    const redirectPath = to.query.redirect as string
    if (redirectPath && redirectPath !== '/login' && redirectPath !== '/register') {
      next(redirectPath)
    } else {
      next('/')
    }
  } else {
    next()
  }
})

export default router
