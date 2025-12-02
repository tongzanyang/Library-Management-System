export interface Book {
  book_id: string
  book_name: string
  author: string
  price: number
  remark?: string | null
  created_at?: string | null
  updated_at?: string | null
}

export interface BookPayload {
  book_name: string
  author: string
  price?: number | null
  remark?: string | null
}

export interface BookQueryParams {
  page?: number
  size?: number
  keyword?: string
  sort_by?: string
  order?: 'asc' | 'desc'
}

