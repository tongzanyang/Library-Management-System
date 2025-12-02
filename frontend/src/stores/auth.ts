import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { LoginPayload } from '@/types/auth'
import type { User } from '@/types/user'
import { fetchCurrentUser, login as loginRequest, logout as logoutRequest } from '@/services/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const loading = ref(false)
  const initialized = ref(false)

  const isAuthenticated = computed(() => Boolean(user.value))
  const isAdmin = computed(() => user.value?.user_type === 0)

  const setUser = (value: User | null) => {
    user.value = value
  }

  const reset = () => {
    user.value = null
    initialized.value = false
  }

  const checkSession = async () => {
    if (initialized.value) {
      return user.value
    }
    try {
      const { user: current } = await fetchCurrentUser()
      user.value = current
      return current
    } catch (error) {
      user.value = null
      return null
    } finally {
      initialized.value = true
    }
  }

  const login = async (payload: LoginPayload) => {
    loading.value = true
    try {
      const { user: loggedInUser } = await loginRequest(payload)
      user.value = loggedInUser
      initialized.value = true
      return loggedInUser
    } catch (error) {
      throw error
    } finally {
      loading.value = false
    }
  }

  const logout = async () => {
    try {
      await logoutRequest()
    } catch (error) {
      // 即使请求失败，也要清除本地状态
      console.error('退出登录请求失败:', error)
    } finally {
      reset()
      initialized.value = false  // 重置为false，让下次访问时重新检查session
    }
  }

  return {
    user,
    loading,
    initialized,
    isAuthenticated,
    isAdmin,
    setUser,
    reset,
    checkSession,
    login,
    logout,
  }
})

