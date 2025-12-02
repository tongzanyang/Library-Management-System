export interface LoginHistory {
  visit_id: string
  username: string
  ip_address: string
  user_type: number
  login_time: string | null
}

export interface LoginHistoryQuery {
  page?: number
  size?: number
  keyword?: string
}

export interface LoginHistoryListResponse {
  items: LoginHistory[]
  total: number
  page: number
  size: number
}

