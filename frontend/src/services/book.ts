import http from './http'
import type { Book, BookPayload, BookQueryParams } from '@/types/book'

interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
}

export const listBooks = async (params: BookQueryParams = {}) => {
  const response = await http.get<PaginatedResponse<Book>>('/books/book_info', { params })
  return response.data
}

export const createBook = async (payload: BookPayload) => {
  const response = await http.post<{ message: string; book: Book }>('/books/book_add', payload)
  return response.data
}

export const updateBook = async (id: string, payload: Partial<BookPayload>) => {
  const response = await http.put<{ message: string; book: Book }>(`/books/book_update/${id}`, payload)
  return response.data
}

export const deleteBook = async (id: string) => {
  const response = await http.delete<{ message: string }>(`/books/book_delete/${id}`)
  return response.data
}

