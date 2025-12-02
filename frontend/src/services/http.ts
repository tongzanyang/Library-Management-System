import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:5000',
  timeout: 10000,
  withCredentials: true,
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      // 只有在非登录页面时才重置，避免登录页面被重置
      if (window.location.pathname !== '/login') {
      authStore.reset()
      }
    }
    return Promise.reject(error)
  },
)

export default http

