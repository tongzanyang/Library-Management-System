import http from './http'
import type { BookDetail, BookDetailResponse } from '@/types/bookDetail'

export const fetchBookDetail = async (bookId: string) => {
  const response = await http.get<BookDetailResponse>(`/book_detail/detail/${bookId}`)
  return response.data
}

export const updateBookDetail = async (bookId: string, payload: Partial<BookDetail>) => {
  const response = await http.put<{ message: string; detail: BookDetail }>(
    `/book_detail/detail/${bookId}`,
    payload,
  )
  return response.data
}

