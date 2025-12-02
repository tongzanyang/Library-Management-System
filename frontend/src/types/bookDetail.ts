export interface BookDetail {
  detail_id: string
  book_id: string
  buy_count: number
  like_count: number
  read_count: number
  created_at?: string | null
  updated_at?: string | null
}

export interface BookDetailResponse {
  book: {
    book_id: string
    book_name: string
    author: string
    price: number
    remark?: string | null
    created_at?: string | null
    updated_at?: string | null
  }
  detail: BookDetail
}

