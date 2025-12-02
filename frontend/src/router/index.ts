import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import AdminLayout from '@/layouts/AdminLayout.vue'
import { useAuthStore } from '@/stores/auth'

const Dashboard = () => import('@/views/dashboard/Dashboard.vue')
const UserList = () => import('@/views/users/UserList.vue')
const BookList = () => import('@/views/books/BookList.vue')
const LoginHistory = () => import('@/views/system/LoginHistory.vue')
const Login = () => import('@/views/auth/Login.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'login',
    component: Login,
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: AdminLayout,
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: { name: 'dashboard' } },
      {
        path: 'dashboard',
        name: 'dashboard',
        component: Dashboard,
        meta: { title: '仪表盘' },
      },
      {
        path: 'users',
        name: 'users',
        component: UserList,
        meta: { title: '用户管理', requiresAdmin: true },
      },
      {
        path: 'books',
        name: 'books',
        component: BookList,
        meta: { title: '图书管理' },
      },
      {
        path: 'system/login-history',
        name: 'login-history',
        component: LoginHistory,
        meta: { title: '登录历史', requiresAdmin: true },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: { name: 'dashboard' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, _from, next) => {
  const authStore = useAuthStore()
  
  // 如果是登录页且已登录，直接跳转到dashboard
  if (to.name === 'login' && authStore.isAuthenticated) {
    next({ name: 'dashboard' })
    return
  }
  
  // 检查session（只在未初始化时检查）
  if (!authStore.initialized) {
  await authStore.checkSession()
  }

  // 需要登录的页面
  if (to.meta?.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'login', query: { redirect: to.fullPath } })
    return
  }

  // 需要管理员权限的页面
  if (to.meta?.requiresAdmin && !authStore.isAdmin) {
    next({ name: 'dashboard' })
    return
  }

  next()
})

router.afterEach((to) => {
  const title = (to.meta?.title as string | undefined) ?? '后台管理'
  document.title = `后台管理 - ${title}`
})

export default router
