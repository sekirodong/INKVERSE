/**
 * Vue Router 配置
 * 定义应用的路由和导航守卫
 */
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { adminRoutes, adminGuard } from '../admin/router'

/**
 * 路由定义
 */
const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: {
      requiresAuth: false,
      title: '登录 - 墨见浮生',
    },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue'),
    meta: {
      requiresAuth: false,
      title: '注册 - 墨见浮生',
    },
  },
  {
    path: '/',
    redirect: '/dashboard',
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/DashboardView.vue'),
    meta: {
      requiresAuth: true,
      title: '控制台 - 墨见浮生',
    },
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/ProfileView.vue'),
    meta: {
      requiresAuth: true,
      title: '藏经阁 - 墨见浮生',
    },
  },
  {
    path: '/soul-colorist',
    name: 'SoulColorist',
    component: () => import('../views/SoulColoristView.vue'),
    meta: {
      requiresAuth: true,
      title: '灵魂调色师 - 墨见浮生',
    },
  },
  {
    path: '/mbti',
    name: 'MBTI',
    component: () => import('../views/MBTIView.vue'),
    meta: {
      requiresAuth: true,
      title: 'MBTI灵魂骨架 - 墨见浮生',
    },
  },
  {
    path: '/tarot',
    name: 'Tarot',
    component: () => import('../views/AetheriaView.vue'),
    meta: {
      requiresAuth: true,
      title: 'AETHERIA - 塔罗灵视',
    },
  },
  {
    path: '/lingji',
    name: 'Lingji',
    component: () => import('../views/LingjiView.vue'),
    meta: {
      requiresAuth: true,
      title: '灵机阁 - 墨见浮生',
    },
  },
  {
    path: '/nine-numbers',
    name: 'NineNumbers',
    component: () => import('../views/NineNumbersView.vue'),
    meta: {
      requiresAuth: true,
      title: '灵宫九数 - 墨见浮生',
    },
  },
  {
    path: '/bazi',
    name: 'Bazi',
    component: () => import('../views/BaziView.vue'),
    meta: {
      requiresAuth: true,
      title: '八字排盘 - 墨见浮生',
    },
  },
  {
    path: '/peachblossom',
    name: 'PeachBlossom',
    component: () => import('../views/PeachBlossomView.vue'),
    meta: {
      requiresAuth: true,
      title: '桃花潭 - 墨见浮生',
    },
  },
  {
    path: '/peachblossom-match',
    name: 'PeachBlossomMatch',
    component: () => import('../views/PeachBlossomMatchView.vue'),
    meta: {
      requiresAuth: true,
      title: '桃花谭 · 寻缘 - 墨见浮生',
    },
  },
  {
    path: '/inquiry',
    name: 'Inquiry',
    component: () => import('../views/InquiryView.vue'),
    meta: {
      requiresAuth: true,
      title: '灵魂探讨 - 墨见浮生',
    },
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('../views/NotificationCenterView.vue'),
    meta: {
      requiresAuth: true,
      title: '通知中心 - 墨见浮生',
    },
  },
  {
    path: '/recharge',
    name: 'Recharge',
    component: () => import('../views/RechargeView.vue'),
    meta: {
      requiresAuth: true,
      title: '充值中心 - 墨见浮生',
    },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/',
  },
  // Admin routes
  ...adminRoutes,
]

/**
 * 创建路由实例
 */
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
})

/**
 * 全局前置守卫
 * 在每次路由跳转前执行，用于：
 * 1. 检查认证状态
 * 2. 保护需要认证的路由
 * 3. 重定向已认证用户
 * 4. 设置页面标题
 */
router.beforeEach(async (to, _from, next) => {
  // Handle admin routes separately - admin guard handles its own auth store
  if (to.path.startsWith('/admin')) {
    // Set page title for admin routes
    if (to.meta.title) {
      document.title = `${to.meta.title} - 墨见浮生管理后台`
    }
    // Use admin guard - it will handle authentication with admin auth store
    return adminGuard(to, _from, next)
  }

  // For user routes, use user auth store
  const authStore = useAuthStore()

  // 设置页面标题
  if (to.meta.title) {
    document.title = to.meta.title as string
  }

  // 如果还没有检查过认证状态，先检查一次
  // 这确保在首次导航时能正确判断用户是否已登录
  if (!authStore.isAuthenticated && !authStore.loading) {
    await authStore.checkAuth()
  }

  // 判断目标路由是否需要认证
  const requiresAuth = to.meta.requiresAuth !== false

  if (requiresAuth && !authStore.isAuthenticated) {
    // 需要认证但用户未登录，重定向到登录页
    // 保存原始目标路由，登录后可以跳转回去
    next({
      name: 'Login',
      query: { redirect: to.fullPath },
    })
  } else if (!requiresAuth && authStore.isAuthenticated) {
    // 已登录用户访问登录/注册页
    // 如果用户明确要去登录页或注册页，说明想切换账号或注册新账号
    // 先登出当前账号，再进入目标页面
    if (to.name === 'Login' || to.name === 'Register') {
      // 清除当前认证状态（允许用户切换账号/注册新账号）
      localStorage.removeItem('astryx_auth_token')
      await authStore.logout()
      next()
    } else {
      // 其他不需要认证的页面，重定向到控制台
      const redirectPath = to.query.redirect as string
      if (redirectPath && redirectPath !== '/login' && redirectPath !== '/register') {
        next(redirectPath)
      } else {
        next('/dashboard')
      }
    }
  } else {
    // 其他情况，正常导航
    next()
  }
})

/**
 * 全局后置钩子
 * 在路由跳转完成后执行
 */
router.afterEach((to, from) => {
  console.log(`🖥️ Web Navigation: ${from.path} -> ${to.path}`)
})

export default router
