import type { Component } from 'vue'
import { Monitor, UserFilled, Reading, Histogram } from '@element-plus/icons-vue'

export interface MenuItem {
  name: string
  title: string
  icon?: Component
  requiresAdmin?: boolean
  children?: Array<{
    name: string
    title: string
    icon?: Component
    requiresAdmin?: boolean
  }>
}

const menuItems: MenuItem[] = [
  {
    name: 'dashboard',
    title: '仪表盘',
    icon: Monitor,
  },
  {
    name: 'users',
    title: '用户管理',
    icon: UserFilled,
    requiresAdmin: true,
  },
  {
    name: 'books',
    title: '图书管理',
    icon: Reading,
  },
  {
    name: 'system',
    title: '系统监控',
    icon: Histogram,
    requiresAdmin: true,
    children: [
      {
        name: 'login-history',
        title: '登录历史',
      },
    ],
  },
]

export default menuItems
