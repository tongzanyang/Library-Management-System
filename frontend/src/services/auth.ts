import http from './http'
import type { LoginPayload } from '@/types/auth'
import type { User } from '@/types/user'

interface AuthResponse {
  message: string
  user: User
}

export const login = async (payload: LoginPayload) => {
  const response = await http.post<AuthResponse>('/auth/login', payload)
  return response.data
}

export const logout = async () => {
  const response = await http.post<{ message: string }>('/auth/logout')
  return response.data
}

export const fetchCurrentUser = async () => {
  const response = await http.get<{ user: User }>('/auth/me')
  return response.data
}


