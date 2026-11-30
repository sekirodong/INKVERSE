/**
 * Unit Tests for Router Guards
 * 
 * Tests:
 * - Unauthenticated users are redirected to login
 * - Users without permission are redirected to 403
 * - Authenticated users can access protected routes
 * - Login redirect works correctly
 * 
 * Requirements: 7.4, 7.6
 */

import { describe, it, expect, beforeEach, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import type { RouteLocationNormalized, NavigationGuardNext } from 'vue-router'
import { authGuard, permissionGuard, loginRedirectGuard, adminGuard } from '../guards'
import { useAuthStore } from '../../stores/auth'
import { usePermissionStore } from '../../stores/permission'

// Mock Element Plus
vi.mock('element-plus', () => ({
  ElMessage: {
    warning: vi.fn(),
    error: vi.fn()
  }
}))

describe('Router Guards', () => {
  let next: NavigationGuardNext
  let mockRoute: Partial<RouteLocationNormalized>
  let mockFrom: Partial<RouteLocationNormalized>

  beforeEach(() => {
    // Setup Pinia
    setActivePinia(createPinia())

    // Mock next function
    next = vi.fn()

    // Mock routes
    mockRoute = {
      path: '/admin/dashboard',
      fullPath: '/admin/dashboard',
      meta: {},
      query: {}
    }

    mockFrom = {
      path: '/admin/login',
      fullPath: '/admin/login',
      meta: {},
      query: {}
    }

    // Clear localStorage
    localStorage.clear()
  })

  describe('authGuard', () => {
    it('should allow access when route does not require auth', () => {
      const route = {
        ...mockRoute,
        meta: { requiresAuth: false }
      } as RouteLocationNormalized

      authGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should allow access when user is authenticated', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        ...mockRoute,
        meta: { requiresAuth: true }
      } as RouteLocationNormalized

      authGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should redirect to login when user is not authenticated', () => {
      const route = {
        ...mockRoute,
        path: '/admin/users',
        fullPath: '/admin/users',
        meta: { requiresAuth: true }
      } as RouteLocationNormalized

      authGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith({
        path: '/admin/login',
        query: { redirect: '/admin/users' }
      })
    })

    it('should preserve query parameters in redirect', () => {
      const route = {
        ...mockRoute,
        path: '/admin/users',
        fullPath: '/admin/users?page=2',
        meta: { requiresAuth: true }
      } as RouteLocationNormalized

      authGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith({
        path: '/admin/login',
        query: { redirect: '/admin/users?page=2' }
      })
    })
  })

  describe('permissionGuard', () => {
    it('should allow access when route does not require permission', () => {
      const route = {
        ...mockRoute,
        meta: {}
      } as RouteLocationNormalized

      permissionGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should allow access when user has required permission', () => {
      const permissionStore = usePermissionStore()
      permissionStore.permissions = ['users:view', 'users:create']

      const route = {
        ...mockRoute,
        path: '/admin/users',
        meta: { permission: 'users:view' }
      } as RouteLocationNormalized

      permissionGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should redirect to 403 when user lacks required permission', () => {
      const permissionStore = usePermissionStore()
      permissionStore.permissions = ['users:view']

      const route = {
        ...mockRoute,
        path: '/admin/users/create',
        meta: { permission: 'users:create' }
      } as RouteLocationNormalized

      permissionGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/403')
    })

    it('should redirect to 403 when user has no permissions', () => {
      const permissionStore = usePermissionStore()
      permissionStore.permissions = []

      const route = {
        ...mockRoute,
        path: '/admin/users',
        meta: { permission: 'users:view' }
      } as RouteLocationNormalized

      permissionGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/403')
    })
  })

  describe('loginRedirectGuard', () => {
    it('should allow access to login page when not authenticated', () => {
      const route = {
        path: '/admin/login',
        fullPath: '/admin/login',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      loginRedirectGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should redirect to dashboard when authenticated user visits login', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        path: '/admin/login',
        fullPath: '/admin/login',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      loginRedirectGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/dashboard')
    })

    it('should redirect to original destination when redirect query exists', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        path: '/admin/login',
        fullPath: '/admin/login?redirect=/admin/users',
        meta: {},
        query: { redirect: '/admin/users' }
      } as RouteLocationNormalized

      loginRedirectGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/users')
    })

    it('should allow access to non-login pages', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        path: '/admin/dashboard',
        fullPath: '/admin/dashboard',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      loginRedirectGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })
  })

  describe('adminGuard (combined)', () => {
    it('should handle login redirect for authenticated users', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        path: '/admin/login',
        fullPath: '/admin/login',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      adminGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/dashboard')
    })

    it('should check authentication for protected routes', () => {
      const route = {
        path: '/admin/users',
        fullPath: '/admin/users',
        meta: { requiresAuth: true },
        query: {}
      } as RouteLocationNormalized

      adminGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith({
        path: '/admin/login',
        query: { redirect: '/admin/users' }
      })
    })

    it('should check permissions for authenticated users', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const permissionStore = usePermissionStore()
      permissionStore.permissions = []

      const route = {
        path: '/admin/users',
        fullPath: '/admin/users',
        meta: { requiresAuth: true, permission: 'users:view' },
        query: {}
      } as RouteLocationNormalized

      adminGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/403')
    })

    it('should allow access when all checks pass', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const permissionStore = usePermissionStore()
      permissionStore.permissions = ['users:view']

      const route = {
        path: '/admin/users',
        fullPath: '/admin/users',
        meta: { requiresAuth: true, permission: 'users:view' },
        query: {}
      } as RouteLocationNormalized

      adminGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should allow access to public routes', () => {
      const route = {
        path: '/admin/404',
        fullPath: '/admin/404',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      adminGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })
  })

  describe('Edge Cases', () => {
    it('should handle missing meta object', () => {
      const route = {
        path: '/admin/dashboard',
        fullPath: '/admin/dashboard',
        query: {}
      } as RouteLocationNormalized

      authGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })

    it('should handle empty query object', () => {
      const authStore = useAuthStore()
      authStore.accessToken = 'test-token'

      const route = {
        path: '/admin/login',
        fullPath: '/admin/login',
        meta: {},
        query: {}
      } as RouteLocationNormalized

      loginRedirectGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith('/admin/dashboard')
    })

    it('should handle permission check with undefined permission', () => {
      const permissionStore = usePermissionStore()
      permissionStore.permissions = ['users:view']

      const route = {
        path: '/admin/dashboard',
        fullPath: '/admin/dashboard',
        meta: { permission: undefined },
        query: {}
      } as RouteLocationNormalized

      permissionGuard(route, mockFrom as RouteLocationNormalized, next)

      expect(next).toHaveBeenCalledWith()
    })
  })
})
