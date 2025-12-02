import type { LoginHistory } from './loginHistory'

export interface OverviewResponse {
  book_count: number
  user_count: number
  recent_logins: LoginHistory[]
}

