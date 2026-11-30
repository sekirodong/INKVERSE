/**
 * Admin Router Guards
 * Provides authentication and permission checking for admin routes
 * 
 * Requirements: 7.4, 7.6
 */

import type { NavigationGuardNext, RouteLocationNormalized } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { usePermissionStore } from '../stores/permission'
import { ElMessage } from 'element-plus'

/**
 * Authentication guard
 * Checks if user is authenticated before accessing protected routes
 */
export const authGuard = (
  to: RouteLocationNormalized,
  from: RouteLocationNormalized,
  next: NavigationGuardNext
) => {
  const authStore = useAuthStore()

  if (to.meta?.requiresAuth && !authStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    next({
      path: '/admin/login',
      query: { redirect: to.fullPath }
    })
    return
  }

  next()
}

/**
 * Permission guard
 * Checks if user has required permission to access route
 */
export const permissionGuard = (
  to: RouteLocationNormalized,
  from: RouteLocationNormalized,
  next: NavigationGuardNext
) => {
  const permissionStore = usePermissionStore()

  if (to.meta.permission) {
    const hasPermission = permissionStore.checkPermission(to.meta.permission as string)
    
    if (!hasPermission) {
      ElMessage.error('您没有权限访问此页面')
      next('/admin/403')
      return
    }
  }

  next()
}

/**
 * Login redirect guard
 * Redirects authenticated users away from login page
 */
export const loginRedirectGuard = (
  to: RouteLocationNormalized,
  from: RouteLocationNormalized,
  next: NavigationGuardNext
) => {
  const authStore = useAuthStore()

  console.log('[loginRedirectGuard] path:', to.path, 'isAuthenticated:', authStore.isAuthenticated)

  if (to.path === '/admin/login' && authStore.isAuthenticated) {
    const redirect = to.query.redirect as string
    console.log('[loginRedirectGuard] Redirecting to:', redirect || '/admin/dashboard')
    next(redirect || '/admin/dashboard')
    return
  }

  next()
}

/**
 * Combined admin guard
 * Applies all guards in sequence
 */
export const adminGuard = (
  to: RouteLocationNormalized,
  from: RouteLocationNormalized,
  next: NavigationGuardNext
) => {
  console.log('[adminGuard] Navigating to:', to.path, 'from:', from.path)
  
  // Check login redirect first
  if (to.path === '/admin/login') {
    return loginRedirectGuard(to, from, next)
  }

  // Check authentication
  if (to.meta?.requiresAuth) {
    const authStore = useAuthStore()
    console.log('[adminGuard] Route requires auth, isAuthenticated:', authStore.isAuthenticated)
    
    if (!authStore.isAuthenticated) {
      return authGuard(to, from, next)
    }

    // Check permission
    if (to.meta.permission) {
      return permissionGuard(to, from, next)
    }
  }

  console.log('[adminGuard] Allowing navigation to:', to.path)
  next()
}
