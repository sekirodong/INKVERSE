/**
 * Unit Tests for Axios Interceptors
 * 
 * Tests:
 * - Request interceptor adds JWT token
 * - 401 response triggers token refresh
 * - Refresh failure redirects to login
 * - 403/500 errors are handled properly
 * 
 * Requirements: 11.2, 11.3, 11.4
 */

import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import axios, { type AxiosInstance } from 'axios'
import MockAdapter from 'axios-mock-adapter'
import { setupInterceptors } from '../interceptors'

describe('Axios Interceptors', () => {
  let axiosInstance: AxiosInstance
  let mock: MockAdapter

  beforeEach(() => {
    // Create fresh axios instance for each test
    axiosInstance = axios.create({
      baseURL: 'http://localhost:5000/api/admin'
    })

    // Setup mock adapter
    mock = new MockAdapter(axiosInstance)

    // Setup interceptors
    setupInterceptors(axiosInstance)

    // Clear localStorage
    localStorage.clear()

    // Mock window.location
    delete (window as any).location
    window.location = { href: '', pathname: '/' } as any
  })

  afterEach(() => {
    mock.restore()
    vi.clearAllMocks()
  })

  describe('Request Interceptor', () => {
    it('should add JWT token to Authorization header when token exists', async () => {
      // Setup
      const token = 'test-access-token'
      localStorage.setItem('admin_access_token', token)
      mock.onGet('/test').reply(200, { ok: true })

      // Execute
      await axiosInstance.get('/test')

      // Verify
      const request = mock.history.get[0]
      expect(request.headers?.Authorization).toBe(`Bearer ${token}`)
    })

    it('should not add Authorization header when token does not exist', async () => {
      // Setup
      mock.onGet('/test').reply(200, { ok: true })

      // Execute
      await axiosInstance.get('/test')

      // Verify
      const request = mock.history.get[0]
      expect(request.headers?.Authorization).toBeUndefined()
    })
  })

  describe('Response Interceptor - Token Refresh', () => {
    it('should refresh token and retry request on 401 error', async () => {
      // Setup
      const oldToken = 'old-access-token'
      const newToken = 'new-access-token'
      const refreshToken = 'refresh-token'

      localStorage.setItem('admin_access_token', oldToken)
      localStorage.setItem('admin_refresh_token', refreshToken)

      // First request fails with 401
      mock.onGet('/protected').replyOnce(401, { error: 'Token expired' })

      // Refresh endpoint returns new token
      mock.onPost('http://localhost:5000/api/admin/auth/refresh').reply(200, {
        access_token: newToken
      })

      // Retry succeeds
      mock.onGet('/protected').reply(200, { ok: true, data: 'protected data' })

      // Execute
      const response = await axiosInstance.get('/protected')

      // Verify
      expect(response.ok).toBe(true)
      expect(response.data).toBe('protected data')
      expect(localStorage.getItem('admin_access_token')).toBe(newToken)

      // Verify refresh was called
      const refreshRequest = mock.history.post.find(
        req => req.url === 'http://localhost:5000/api/admin/auth/refresh'
      )
      expect(refreshRequest).toBeDefined()
      expect(JSON.parse(refreshRequest!.data)).toEqual({ refresh_token: refreshToken })
    })

    it('should redirect to login when refresh token is missing', async () => {
      // Setup
      localStorage.setItem('admin_access_token', 'old-token')
      // No refresh token

      mock.onGet('/protected').reply(401, { error: 'Token expired' })

      // Execute & Verify
      try {
        await axiosInstance.get('/protected')
        expect.fail('Should have thrown error')
      } catch (error) {
        expect(window.location.href).toBe('/admin/login')
        expect(localStorage.getItem('admin_access_token')).toBeNull()
        expect(localStorage.getItem('admin_refresh_token')).toBeNull()
        expect(localStorage.getItem('admin_user')).toBeNull()
      }
    })

    it('should redirect to login when token refresh fails', async () => {
      // Setup
      localStorage.setItem('admin_access_token', 'old-token')
      localStorage.setItem('admin_refresh_token', 'invalid-refresh-token')

      mock.onGet('/protected').reply(401, { error: 'Token expired' })
      mock.onPost('http://localhost:5000/api/admin/auth/refresh').reply(401, {
        error: 'Invalid refresh token'
      })

      // Execute & Verify
      try {
        await axiosInstance.get('/protected')
        expect.fail('Should have thrown error')
      } catch (error) {
        expect(window.location.href).toBe('/admin/login')
        expect(localStorage.getItem('admin_access_token')).toBeNull()
        expect(localStorage.getItem('admin_refresh_token')).toBeNull()
        expect(localStorage.getItem('admin_user')).toBeNull()
      }
    })

    it('should not retry request more than once', async () => {
      // Setup
      localStorage.setItem('admin_access_token', 'token')
      localStorage.setItem('admin_refresh_token', 'refresh')

      // Always return 401
      mock.onGet('/protected').reply(401, { error: 'Unauthorized' })
      mock.onPost('http://localhost:5000/api/admin/auth/refresh').reply(200, {
        access_token: 'new-token'
      })

      // Execute & Verify
      try {
        await axiosInstance.get('/protected')
        expect.fail('Should have thrown error')
      } catch (error) {
        // Should only attempt refresh once
        const refreshRequests = mock.history.post.filter(
          req => req.url === 'http://localhost:5000/api/admin/auth/refresh'
        )
        expect(refreshRequests.length).toBe(1)
      }
    })
  })

  describe('Response Interceptor - Error Handling', () => {
    it('should handle 403 Forbidden error', async () => {
      // Setup
      mock.onGet('/forbidden').reply(403, { error: 'Permission denied' })

      // Execute & Verify
      try {
        await axiosInstance.get('/forbidden')
        expect.fail('Should have thrown error')
      } catch (error: any) {
        expect(error.response.status).toBe(403)
      }
    })

    it('should handle 500 Internal Server Error', async () => {
      // Setup
      mock.onGet('/error').reply(500, { error: 'Internal server error' })

      // Execute & Verify
      try {
        await axiosInstance.get('/error')
        expect.fail('Should have thrown error')
      } catch (error: any) {
        expect(error.response.status).toBe(500)
      }
    })

    it('should return response data directly for successful requests', async () => {
      // Setup
      const responseData = { ok: true, data: { id: 1, name: 'Test' } }
      mock.onGet('/success').reply(200, responseData)

      // Execute
      const response = await axiosInstance.get('/success')

      // Verify - should return data directly, not wrapped in response object
      expect(response).toEqual(responseData)
    })
  })

  describe('Edge Cases', () => {
    it('should not redirect to login if already on login page', async () => {
      // Setup
      window.location.pathname = '/admin/login'
      localStorage.setItem('admin_access_token', 'token')
      // No refresh token

      mock.onGet('/protected').reply(401, { error: 'Unauthorized' })

      // Execute & Verify
      try {
        await axiosInstance.get('/protected')
        expect.fail('Should have thrown error')
      } catch (error) {
        // Should not change href if already on login page
        expect(window.location.href).toBe('')
      }
    })
  })
})
