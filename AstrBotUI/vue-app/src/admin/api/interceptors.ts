/**
 * Axios Interceptors for Admin API
 * 
 * Handles:
 * - Automatic JWT token injection
 * - Token refresh on 401 errors
 * - Error handling for 403, 500 errors
 * - Redirect to login on authentication failure
 * 
 * Requirements: 11.2, 11.3, 11.4
 */

import type { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios'
import axios from 'axios'
import { ElMessage } from 'element-plus'

// Use relative path so that in production the Nginx proxy forwards to the cloud backend.
const API_BASE_URL = '/api'

/**
 * Setup request interceptor
 * Automatically adds JWT token to Authorization header
 */
export function setupRequestInterceptor(axiosInstance: AxiosInstance) {
  axiosInstance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      const token = localStorage.getItem('admin_access_token')
      if (token && config.headers) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    },
    (error: AxiosError) => {
      return Promise.reject(error)
    }
  )
}

/**
 * Setup response interceptor
 * Handles token refresh and error responses
 */
export function setupResponseInterceptor(axiosInstance: AxiosInstance) {
  axiosInstance.interceptors.response.use(
    (response) => {
      // 后端统一返回格式: { ok: true, data: {...}, message: '' }
      // 拦截器直接返回 response.data.data,前端组件直接访问数据字段
      return response.data.data
    },
    async (error: AxiosError) => {
      const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

      // Handle 401 Unauthorized - attempt token refresh
      if (error.response?.status === 401 && !originalRequest._retry) {
        originalRequest._retry = true

        try {
          const refreshToken = localStorage.getItem('admin_refresh_token')
          if (!refreshToken) {
            throw new Error('No refresh token available')
          }

          // Call refresh endpoint
          // Backend uses @jwt_required(refresh=True) which reads from Authorization header
          const response = await axios.post(
            `${API_BASE_URL}/admin/auth/refresh`,
            {},
            { headers: { Authorization: `Bearer ${refreshToken}` } }
          )

          // 响应格式: { ok: true, data: { access_token }, message }
          const newAccessToken = response.data.data?.access_token || response.data.access_token
          localStorage.setItem('admin_access_token', newAccessToken)

          // Retry original request with new token
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${newAccessToken}`
          }
          return axiosInstance(originalRequest)
        } catch (refreshError) {
          // Refresh failed - clear storage and redirect to login
          clearAuthStorage()
          redirectToLogin()
          return Promise.reject(refreshError)
        }
      }

      // Handle 403 Forbidden
      if (error.response?.status === 403) {
        ElMessage.error('权限不足，无法访问此资源')
      }

      // Handle 500 Internal Server Error
      if (error.response?.status === 500) {
        ElMessage.error('服务器错误，请稍后重试')
      }

      // Handle other errors with custom error message
      if (error.response?.data && typeof error.response.data === 'object') {
        const errorData = error.response.data as { error?: string }
        if (errorData.error) {
          ElMessage.error(errorData.error)
        }
      }

      return Promise.reject(error)
    }
  )
}

/**
 * Clear authentication storage
 */
function clearAuthStorage() {
  localStorage.removeItem('admin_access_token')
  localStorage.removeItem('admin_refresh_token')
  localStorage.removeItem('admin_user')
}

/**
 * Redirect to login page
 */
function redirectToLogin() {
  // Avoid redirect loop if already on login page
  if (!window.location.pathname.includes('/admin/login')) {
    window.location.href = '/admin/login'
  }
}

/**
 * Setup all interceptors for an axios instance
 */
export function setupInterceptors(axiosInstance: AxiosInstance) {
  setupRequestInterceptor(axiosInstance)
  setupResponseInterceptor(axiosInstance)
}
