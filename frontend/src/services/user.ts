import http from './http'
import type { User, UserPayload, UserQueryParams } from '@/types/user'

interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
}

export const listUsers = async (params: UserQueryParams = {}) => {
  const response = await http.get<PaginatedResponse<User>>('/auth/users', { params })
  return response.data
}

export const createUser = async (payload: UserPayload) => {
  const response = await http.post<{ message: string; user: User }>('/auth/users', payload)
  return response.data
}

export const updateUser = async (id: string, payload: Partial<UserPayload>) => {
  const response = await http.put<{ message: string; user: User }>(`/auth/users/${id}`, payload)
  return response.data
}

export const deleteUser = async (id: string) => {
  const response = await http.delete<{ message: string }>(`/auth/users/${id}`)
  return response.data
}

