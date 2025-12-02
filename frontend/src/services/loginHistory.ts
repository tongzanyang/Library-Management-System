import http from './http'
import type { LoginHistoryListResponse, LoginHistoryQuery } from '@/types/loginHistory'

export const listLoginHistory = async (params: LoginHistoryQuery = {}) => {
  const response = await http.get<LoginHistoryListResponse>('/system/login_history', { params })
  return response.data
}

