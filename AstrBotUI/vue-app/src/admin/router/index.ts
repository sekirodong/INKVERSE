import { type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { usePermissionStore } from '../stores/permission'
import { ElMessage } from 'element-plus'

// Admin routes definition
export const adminRoutes: RouteRecordRaw[] = [
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false, title: '管理员登录' }
  },
  {
    path: '/admin',
    redirect: '/admin/dashboard',
    component: () => import('../components/Layout.vue'),
    meta: { requiresAuth: true, isAdmin: true },
    children: [
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '仪表盘', requiresAuth: true, isAdmin: true }
      },
      // User Management
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('../views/users/UserList.vue'),
        meta: { title: '用户列表', requiresAuth: true, permission: 'user:read' }
      },
      {
        path: 'roles',
        name: 'AdminRoles',
        component: () => import('../views/roles/RoleList.vue'),
        meta: { title: '角色管理', requiresAuth: true, permission: 'role:read' }
      },
      {
        path: 'permissions',
        name: 'AdminPermissions',
        component: () => import('../views/permissions/PermissionTree.vue'),
        meta: { title: '权限管理', requiresAuth: true, permission: 'permission:read' }
      },
      // Dictionary Management
      {
        path: 'dictionary',
        name: 'AdminDictionary',
        component: () => import('../views/dictionary/DictionaryList.vue'),
        meta: { title: '字典管理', requiresAuth: true, permission: 'dictionary:read' }
      },
      // Audit Logs
      {
        path: 'audit',
        name: 'AdminAudit',
        component: () => import('../views/audit/AuditLog.vue'),
        meta: { title: '审计日志', requiresAuth: true, permission: 'audit:read' }
      },
      // System Announcements
      {
        path: 'announcements',
        name: 'AdminAnnouncements',
        component: () => import('../views/announcement/AnnouncementList.vue'),
        meta: { title: '消息管理', requiresAuth: true }
      },
      // Divination Management
      {
        path: 'divination/mbti',
        name: 'AdminDivinationMBTI',
        component: () => import('../views/divination/MBTIQuestions.vue'),
        meta: { title: 'MBTI题库', requiresAuth: true, permission: 'divination:read' }
      },
      {
        path: 'divination/tarot',
        name: 'AdminDivinationTarot',
        component: () => import('../views/divination/TarotCards.vue'),
        meta: { title: '塔罗牌', requiresAuth: true, permission: 'divination:read' }
      },
      {
        path: 'divination/bazi',
        name: 'AdminDivinationBazi',
        component: () => import('../views/divination/BaziContent.vue'),
        meta: { title: '八字解读', requiresAuth: true, permission: 'divination:read' }
      },
      {
        path: 'divination/orders',
        name: 'AdminDivinationOrders',
        component: () => import('../views/divination/DivinationOrders.vue'),
        meta: { title: '订单查询', requiresAuth: true, permission: 'divination:read' }
      },
      // Matching Management
      {
        path: 'matching/profiles',
        name: 'AdminMatchingProfiles',
        component: () => import('../views/matching/ProfileReview.vue'),
        meta: { title: '资料审核', requiresAuth: true, permission: 'matching:read' }
      },
      {
        path: 'matching/config',
        name: 'AdminMatchingConfig',
        component: () => import('../views/matching/MatchingConfig.vue'),
        meta: { title: '算法配置', requiresAuth: true, permission: 'matching:read' }
      }
    ]
  },
  {
    path: '/admin/403',
    name: 'AdminForbidden',
    component: () => import('../views/403.vue'),
    meta: { requiresAuth: false, title: '权限不足' }
  },
  {
    path: '/admin/404',
    name: 'AdminNotFound',
    component: () => import('../views/404.vue'),
    meta: { requiresAuth: false, title: '页面不存在' }
  }
]

/**
 * Admin navigation guard
 * Validates authentication and permissions for admin routes
 * 
 * Requirements: 7.4, 7.6
 */
export const adminGuard = (to: any, from: any, next: any) => {
  const authStore = useAuthStore()
  const permissionStore = usePermissionStore()

  // Check if route requires authentication
  if (to.meta.requiresAuth) {
    if (!authStore.isAuthenticated) {
      ElMessage.warning('请先登录')
      next('/admin/login')
      return
    }

    // Check permission if specified
    if (to.meta.permission) {
      const hasPermission = permissionStore.checkPermission(to.meta.permission)
      if (!hasPermission) {
        ElMessage.error('您没有权限访问此页面')
        next('/admin/403')
        return
      }
    }

    next()
  } else {
    // If already authenticated and trying to access login page, redirect to dashboard
    if (to.path === '/admin/login' && authStore.isAuthenticated) {
      next('/admin/dashboard')
      return
    }
    next()
  }
}

export default adminRoutes

