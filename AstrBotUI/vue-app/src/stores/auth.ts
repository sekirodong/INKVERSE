/**
 * 认证状态管理 Store
 * 使用 Pinia 管理用户认证状态和会话
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, type User, type LoginData, type RegisterData } from '../services/authApi'

/**
 * 认证状态接口
 */
export interface AuthState {
  isAuthenticated: boolean
  user: User | null
  loading: boolean
  error: string | null
}

/**
 * 认证 Store
 * 管理用户登录、注册、登出和会话验证
 */
export const useAuthStore = defineStore('auth', () => {
  // State
  const isAuthenticated = ref<boolean>(false)
  const user = ref<User | null>(null)
  const loading = ref<boolean>(false)
  const error = ref<string | null>(null)

  // Getters
  const username = computed(() => user.value?.username || '')
  const email = computed(() => user.value?.email || '')
  const userId = computed(() => user.value?.id || null)
  const uid = computed(() => user.value?.uid || '')
  const isVerified = computed(() => user.value?.is_verified || false)
  const isAdmin = computed(() => user.value?.is_admin || false)

  // Actions

  /**
   * 用户登录
   * @param credentials 登录凭证（邮箱和密码）
   * @returns API响应
   */
  async function login(credentials: LoginData) {
    loading.value = true
    error.value = null

    try {
      const response = await authApi.login(credentials)

      if (response.ok && response.data) {
        // 登录成功，更新状态
        isAuthenticated.value = true
        user.value = response.data.user
        error.value = null
        
        // 🔥 关键修复：保存token到localStorage
        if (response.data.token) {
          localStorage.setItem('astryx_auth_token', response.data.token)
          console.log('[Auth] Token已保存到localStorage')
        }
        
        return response
      } else {
        // 登录失败
        error.value = response.error || '登录失败'
        isAuthenticated.value = false
        user.value = null
        
        return response
      }
    } catch (err) {
      // 捕获异常
      const errorMessage = err instanceof Error ? err.message : '登录过程中发生错误'
      error.value = errorMessage
      isAuthenticated.value = false
      user.value = null
      
      return {
        ok: false,
        error: errorMessage,
        error_code: 'LOGIN_EXCEPTION',
      }
    } finally {
      loading.value = false
    }
  }

  /**
   * 邮箱验证码登录
   * @param data 登录数据（邮箱和验证码）
   * @returns API响应
   */
  async function loginWithEmailCode(data: { email: string; email_code: string; captcha_id?: string; captcha_code?: string }) {
    loading.value = true
    error.value = null

    try {
      const response = await authApi.loginWithEmailCode(data)

      if (response.ok && response.data) {
        // 登录成功，更新状态
        isAuthenticated.value = true
        user.value = response.data.user
        error.value = null
        
        // 保存token到localStorage
        if (response.data.token) {
          localStorage.setItem('astryx_auth_token', response.data.token)
          console.log('[Auth] Token已保存到localStorage')
        }
        
        return response
      } else {
        // 登录失败
        error.value = response.error || '登录失败'
        isAuthenticated.value = false
        user.value = null
        
        return response
      }
    } catch (err) {
      // 捕获异常
      const errorMessage = err instanceof Error ? err.message : '登录过程中发生错误'
      error.value = errorMessage
      isAuthenticated.value = false
      user.value = null
      
      return {
        ok: false,
        error: errorMessage,
        error_code: 'LOGIN_EXCEPTION',
      }
    } finally {
      loading.value = false
    }
  }

  /**
   * 用户注册
   * @param data 注册数据
   * @returns API响应
   */
  async function register(data: RegisterData) {
    loading.value = true
    error.value = null

    try {
      const response = await authApi.register(data)

      if (response.ok && response.data) {
        // 注册成功，自动登录
        isAuthenticated.value = true
        user.value = response.data.user
        error.value = null
        
        // 🔥 关键修复：保存token到localStorage（注册后自动登录）
        if (response.data.token) {
          localStorage.setItem('astryx_auth_token', response.data.token)
          console.log('[Auth] 注册成功，Token已保存到localStorage')
        }
        
        return response
      } else {
        // 注册失败
        error.value = response.error || '注册失败'
        isAuthenticated.value = false
        user.value = null
        
        return response
      }
    } catch (err) {
      // 捕获异常
      const errorMessage = err instanceof Error ? err.message : '注册过程中发生错误'
      error.value = errorMessage
      isAuthenticated.value = false
      user.value = null
      
      return {
        ok: false,
        error: errorMessage,
        error_code: 'REGISTER_EXCEPTION',
      }
    } finally {
      loading.value = false
    }
  }

  /**
   * 用户登出
   * 清除认证状态并调用后端登出接口
   */
  async function logout() {
    loading.value = true
    error.value = null

    try {
      // 调用后端登出接口
      await authApi.logout()
    } catch (err) {
      // 即使后端登出失败，也要清除前端状态
      console.error('登出请求失败:', err)
    } finally {
      // 清除认证状态
      isAuthenticated.value = false
      user.value = null
      error.value = null
      loading.value = false
      // 清除localStorage中的token
      localStorage.removeItem('astryx_auth_token')
    }
  }

  /**
   * 检查认证状态
   * 验证当前会话是否有效，通常在应用启动时调用
   */
  async function checkAuth() {
    loading.value = true
    error.value = null

    try {
      const response = await authApi.verifySession()

      if (response.ok && response.data?.authenticated && response.data.user) {
        // 会话有效
        isAuthenticated.value = true
        user.value = response.data.user
        error.value = null
      } else {
        // 会话无效或已过期
        isAuthenticated.value = false
        user.value = null
      }
    } catch (err) {
      // 验证失败，清除状态
      console.error('会话验证失败:', err)
      isAuthenticated.value = false
      user.value = null
      error.value = err instanceof Error ? err.message : '会话验证失败'
    } finally {
      loading.value = false
    }
  }

  /**
   * 获取当前用户信息
   * 从后端获取最新的用户信息
   */
  async function fetchCurrentUser() {
    loading.value = true
    error.value = null

    try {
      const response = await authApi.getCurrentUser()

      if (response.ok && response.data) {
        user.value = response.data.user
        isAuthenticated.value = true
        error.value = null
        
        return response
      } else {
        error.value = response.error || '获取用户信息失败'
        
        return response
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : '获取用户信息时发生错误'
      error.value = errorMessage
      
      return {
        ok: false,
        error: errorMessage,
        error_code: 'FETCH_USER_EXCEPTION',
      }
    } finally {
      loading.value = false
    }
  }

  /**
   * 清除错误信息
   */
  function clearError() {
    error.value = null
  }

  /**
   * 重置状态
   * 将所有状态重置为初始值
   */
  function resetState() {
    isAuthenticated.value = false
    user.value = null
    loading.value = false
    error.value = null
  }

  return {
    // State
    isAuthenticated,
    user,
    loading,
    error,
    
    // Getters
    username,
    email,
    userId,
    uid,
    isVerified,
    isAdmin,
    
    // Actions
    login,
    loginWithEmailCode,
    register,
    logout,
    checkAuth,
    fetchCurrentUser,
    clearError,
    resetState,
  }
})
