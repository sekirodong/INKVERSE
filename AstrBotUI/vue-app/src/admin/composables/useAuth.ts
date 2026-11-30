import { computed } from 'vue'
import { useAuthStore } from '../stores/auth'

export function useAuth() {
  const authStore = useAuthStore()

  const user = computed(() => authStore.user)
  const isAuthenticated = computed(() => authStore.isAuthenticated)

  const login = async (username: string, password: string) => {
    await authStore.login(username, password)
  }

  const logout = async () => {
    await authStore.logout()
  }

  const refreshToken = async () => {
    await authStore.refreshAccessToken()
  }

  return {
    user,
    isAuthenticated,
    login,
    logout,
    refreshToken
  }
}
