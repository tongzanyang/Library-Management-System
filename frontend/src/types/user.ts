export interface User {
  id: string
  username: string
  email: string
  user_type: number
  created_at: string | null
  updated_at: string | null
}

export interface UserQueryParams {
  page?: number
  size?: number
  keyword?: string
}

export interface UserPayload {
  username: string
  email: string
  password?: string
  user_type: number
}

