import http from './http'
import type { OverviewResponse } from '@/types/system'

export const fetchOverview = async () => {
  const response = await http.get<OverviewResponse>('/system/overview')
  return response.data
}

