import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { adminApi } from '../api/admin'
import { usePermissionStore } from './permission'

// Local AdminUser interface for auth store (matches backend response)
interface AuthAdminUser {
  id: number
  username: string
  email: string
  is_active: boolean
  roles: string[]
  permissions: string[]
  created_at?: string
  updated_at?: string
}

export const useAuthStore = defineStore('admin-auth', () => {
  const user = ref<AuthAdminUser | null>(null)
  const accessToken = ref<string | null>(null)
  const refreshToken = ref<string | null>(null)

  const isAuthenticated = computed(() => !!accessToken.value)

  // Load tokens from localStorage on init
  const loadFromStorage = () => {
    try {
      const storedAccessToken = localStorage.getItem('admin_access_token')
      const storedRefreshToken = localStorage.getItem('admin_refresh_token')
      const storedUser = localStorage.getItem('admin_user')

      if (storedAccessToken && storedAccessToken !== 'undefined') {
        accessToken.value = storedAccessToken
      }
      if (storedRefreshToken && storedRefreshToken !== 'undefined') {
        refreshToken.value = storedRefreshToken
      }
      if (storedUser && storedUser !== 'undefined') {
        user.value = JSON.parse(storedUser)
      }
    } catch (error) {
      console.error('[authStore] Error loading from storage:', error)
      // Clear corrupted data
      localStorage.removeItem('admin_access_token')
      localStorage.removeItem('admin_refresh_token')
      localStorage.removeItem('admin_user')
    }
  }

  const login = async (username: string, password: string) => {
    const response = await adminApi.login({ username, password })
    
    console.log('[authStore] Login response received:', { 
      hasAccessToken: !!response.access_token,
      hasRefreshToken: !!response.refresh_token,
      hasUser: !!response.user 
    })
    
    // 响应拦截器返回 response.data.data,所以直接访问 response.access_token
    accessToken.value = response.access_token
    refreshToken.value = response.refresh_token
    // Don't set user from login response, will be fetched from /me endpoint
    // user.value = response.user

    // Save to localStorage
    localStorage.setItem('admin_access_token', response.access_token)
    localStorage.setItem('admin_refresh_token', response.refresh_token)
    // Don't save user yet, will be saved after fetching from /me
    
    console.log('[authStore] Tokens saved, isAuthenticated:', isAuthenticated.value)
    
    // Fetch user info with permissions
    await fetchUserInfo()
  }

  const logout = async () => {
    try {
      if (accessToken.value && refreshToken.value) {
        await adminApi.logout({
          access_token: accessToken.value,
          refresh_token: refreshToken.value
        })
      }
    } finally {
      // Clear state and storage
      user.value = null
      accessToken.value = null
      refreshToken.value = null

      localStorage.removeItem('admin_access_token')
      localStorage.removeItem('admin_refresh_token')
      localStorage.removeItem('admin_user')
      
      // Clear permissions from permission store
      const permissionStore = usePermissionStore()
      permissionStore.loadPermissions([])
    }
  }

  const refreshAccessToken = async () => {
    if (!refreshToken.value) {
      throw new Error('No refresh token available')
    }

    const response = await adminApi.refreshToken({ refresh_token: refreshToken.value })
    // 响应拦截器返回 response.data.data,所以直接访问 response.access_token
    accessToken.value = response.access_token

    localStorage.setItem('admin_access_token', response.access_token)
  }

  const loadUser = async () => {
    const response: any = await adminApi.getCurrentUser()
    user.value = response as AuthAdminUser
    localStorage.setItem('admin_user', JSON.stringify(response))
  }

  const fetchUserInfo = async () => {
    try {
      // Call the /me endpoint which returns user info with permissions
      const response: any = await adminApi.getCurrentUser()
      
      // 响应拦截器返回 response.data.data,所以直接使用 response
      user.value = response as AuthAdminUser
      localStorage.setItem('admin_user', JSON.stringify(response))
      
      // Load permissions into permission store
      const permissionStore = usePermissionStore()
      if (response.permissions) {
        // 映射后端权限到前端权限格式
        const mappedPermissions = mapBackendPermissions(response.permissions)
        permissionStore.loadPermissions(mappedPermissions)
        console.log('[authStore] Original permissions:', response.permissions)
        console.log('[authStore] Mapped permissions:', mappedPermissions)
      }
    } catch (error) {
      console.error('[authStore] Error fetching user info:', error)
      throw error
    }
  }

  // 权限映射函数：将后端权限格式映射到前端需要的格式
  const mapBackendPermissions = (backendPermissions: string[]): string[] => {
    const permissionMap: Record<string, string[]> = {
      // 系统管理权限映射
      'system': ['user:read', 'role:read', 'permission:read', 'dictionary:read', 'audit:read'],
      'system:user': ['user:read'],
      'system:user:view': ['user:read'],
      'system:user:read': ['user:read'],
      'system:role': ['role:read'],
      'system:role:view': ['role:read'],
      'system:role:read': ['role:read'],
      'system:permission': ['permission:read'],
      'system:permission:view': ['permission:read'],
      'system:permission:read': ['permission:read'],
      'system:dict': ['dictionary:read'],
      'system:dict:view': ['dictionary:read'],
      'system:dict:read': ['dictionary:read'],
      'system:audit': ['audit:read'],
      'system:audit:view': ['audit:read'],
      'system:audit:read': ['audit:read'],
      
      // 占卜管理权限映射
      'divination': ['divination:read', 'divination:create', 'divination:update', 'divination:delete'],
      'divination:tarot': ['divination:read'],
      'divination:tarot:view': ['divination:read'],
      'divination:tarot:read': ['divination:read'],
      'divination:mbti': ['divination:read'],
      'divination:mbti:view': ['divination:read'],
      'divination:mbti:read': ['divination:read'],
      'divination:bazi': ['divination:read'],
      'divination:bazi:view': ['divination:read'],
      'divination:bazi:read': ['divination:read'],
      'divination:order': ['divination:read'],
      'divination:order:view': ['divination:read'],
      'divination:order:read': ['divination:read'],
      
      // 匹配管理权限映射
      'matching': ['matching:read'],
      'matching:review': ['matching:read'],
      'matching:review:view': ['matching:read'],
      'matching:review:read': ['matching:read'],
      'matching:config': ['matching:read'],
      'matching:config:view': ['matching:read'],
      'matching:config:read': ['matching:read'],
      
      // 按钮权限映射（如果有的话）
      'system:user:create': ['user:create'],
      'system:user:edit': ['user:update'],
      'system:user:update': ['user:update'],
      'system:user:delete': ['user:delete'],
      'system:role:create': ['role:create'],
      'system:role:edit': ['role:update'],
      'system:role:update': ['role:update'],
      'system:role:delete': ['role:delete'],
      'system:role:assign': ['role:assign_permissions'],
      'system:permission:create': ['permission:create'],
      'system:permission:edit': ['permission:update'],
      'system:permission:update': ['permission:update'],
      'system:permission:delete': ['permission:delete'],
      'system:dict:create': ['dictionary:create'],
      'system:dict:edit': ['dictionary:update'],
      'system:dict:update': ['dictionary:update'],
      'system:dict:delete': ['dictionary:delete'],
      'divination:create': ['divination:create'],
      'divination:edit': ['divination:update'],
      'divination:update': ['divination:update'],
      'divination:delete': ['divination:delete'],
      'matching:approve': ['matching:approve'],
      'matching:reject': ['matching:reject'],
    }
    
    const frontendPermissions: string[] = []
    
    backendPermissions.forEach(backendPerm => {
      if (permissionMap[backendPerm]) {
        // 映射到前端权限
        frontendPermissions.push(...permissionMap[backendPerm])
      } else {
        // 如果没有映射规则，直接使用原权限（可能是前端格式的权限）
        frontendPermissions.push(backendPerm)
      }
    })
    
    // 去重并返回
    return [...new Set(frontendPermissions)]
  }

  // Initialize from storage
  loadFromStorage()

  return {
    user,
    accessToken,
    refreshToken,
    isAuthenticated,
    login,
    logout,
    refreshAccessToken,
    loadUser,
    fetchUserInfo
  }
})
