<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import menuItems from '@/navigation/menu'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const activeMenu = computed(() => route.name as string)
const sidebarMenu = computed(() =>
  menuItems.filter((item) => !item.requiresAdmin || authStore.isAdmin),
)

const handleSelect = (index: string) => {
  if (index !== route.name) {
    router.push({ name: index })
  }
}

const handleLogout = async () => {
  try {
  await authStore.logout()
  } catch (error) {
    console.error('退出登录失败:', error)
  } finally {
    // 确保退出后跳转到登录页
  router.replace({ name: 'login' })
  }
}
</script>

<template>
  <div class="admin-layout app-container">
    <aside class="sidebar">
      <div class="sidebar__logo">
        <span class="sidebar__title">图书管理系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="sidebar__menu"
        background-color="transparent"
        text-color="#d1d5db"
        active-text-color="#ffffff"
        @select="handleSelect"
      >
        <template v-for="item in sidebarMenu" :key="item.name">
          <el-sub-menu v-if="item.children && item.children.length" :index="item.name">
            <template #title>
              <el-icon v-if="item.icon">
                <component :is="item.icon" />
              </el-icon>
              <span>{{ item.title }}</span>
            </template>
            <el-menu-item
              v-for="child in item.children.filter((c) => !c.requiresAdmin || authStore.isAdmin)"
              :key="child.name"
              :index="child.name"
            >
              <el-icon v-if="child.icon">
                <component :is="child.icon" />
              </el-icon>
              <span>{{ child.title }}</span>
            </el-menu-item>
          </el-sub-menu>
          <el-menu-item v-else :index="item.name">
            <el-icon v-if="item.icon">
              <component :is="item.icon" />
            </el-icon>
            <span>{{ item.title }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </aside>
    <section class="main">
      <header class="main__header">
        <h1>{{ route.meta.title }}</h1>
        <div class="main__header-actions">
          <span class="main__header-user">
            {{ authStore.user?.username ?? '未登录' }}
            <span class="main__header-role">
              {{ authStore.isAdmin ? '管理员' : '普通用户' }}
            </span>
          </span>
          <el-button type="primary" link @click="handleLogout">退出登录</el-button>
        </div>
      </header>
      <main class="main__content">
        <router-view :key="route.fullPath" />
      </main>
    </section>
  </div>
</template>

<style lang="scss" scoped>
@use '@/styles/variables' as *;

.admin-layout {
  display: flex;
}

.sidebar {
  width: 240px;
  background-color: $sidebar-bg-color;
  color: $sidebar-text-color;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  position: sticky;
  top: 0;

  &__logo {
    padding: 24px;
    font-weight: 600;
    font-size: 18px;
    color: $sidebar-active-text;
  }

  &__menu {
    border-right: none;
    flex: 1;
    padding-top: 16px;

    :deep(.el-menu-item.is-active) {
      background-color: $sidebar-active-bg;
      border-radius: 6px;
      margin: 0 12px;
    }

    :deep(.el-menu-item) {
      height: 48px;
      line-height: 48px;
      margin: 0 8px;
      border-radius: 6px;
    }
  }
}

.main {
  flex: 1;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: transparent;

  &__header {
    background-color: $header-bg-color;
    padding: 16px 24px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;

    h1 {
      margin: 0;
      font-size: 20px;
      color: $text-color;
    }
  }

  &__header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
    color: $muted-text-color;
  }

  &__header-user {
    display: flex;
    flex-direction: column;
    font-size: 14px;
    color: $text-color;
  }

  &__header-role {
    font-size: 12px;
    color: $muted-text-color;
  }

  &__content {
    flex: 1;
    padding: 24px;
    background-color: $app-bg-color;
  }
}
</style>
