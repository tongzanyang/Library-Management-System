<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { fetchOverview } from '@/services/system'
import { Reading, UserFilled, Clock, Message, Phone } from '@element-plus/icons-vue'

const bookCount = ref<number>(0)
const userCount = ref<number>(0)
const recentLogins = ref<Array<{ username: string; ip_address: string; user_type: number; login_time: string | null }>>([])
const loading = ref(false)

const formatUserType = (t: number) => (t === 0 ? '管理员' : '普通用户')

const formatDate = (value: string | null) => {
  if (!value) return '-'
  try {
    // 不引入额外依赖，浏览器自行解析 ISO 字符串
    const d = new Date(value)
    const pad = (n: number) => String(n).padStart(2, '0')
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
  } catch {
    return value
  }
}

const load = async () => {
  try {
    loading.value = true
    const data = await fetchOverview()
    bookCount.value = Number(data.book_count) || 0
    userCount.value = Number(data.user_count) || 0
    recentLogins.value = Array.isArray(data.recent_logins) ? data.recent_logins.slice(0, 5) : []
  } catch (error: any) {
    const message = error?.response?.data?.error || error?.message || '加载仪表盘数据失败'
    ElMessage.error(message)
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col :span="12">
        <el-card class="dashboard-card" v-loading="loading">
          <div class="dashboard-card__title">
            <el-icon><Reading /></el-icon>
            总藏书量
          </div>
          <div class="dashboard-card__value">{{ bookCount }}</div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="dashboard-card" v-loading="loading">
          <div class="dashboard-card__title">
            <el-icon><UserFilled /></el-icon>
            注册用户
          </div>
          <div class="dashboard-card__value">{{ userCount }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="login-summary" v-loading="loading">
      <div class="login-summary__header">
        <el-icon><Clock /></el-icon>
        <span>用户登录历史（最近）</span>
      </div>
      <el-table :data="recentLogins" border stripe size="small">
        <el-table-column prop="username" label="用户名称" width="160" />
        <el-table-column prop="ip_address" label="登录地址" width="160" />
        <el-table-column label="用户类型" width="120" align="center">
          <template #default="{ row }">{{ formatUserType(row.user_type) }}</template>
        </el-table-column>
        <el-table-column prop="login_time" label="登录时间" min-width="200">
          <template #default="{ row }">{{ formatDate(row.login_time) }}</template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="contact-card">
      <div class="contact-card__header">
        <span>联系信息</span>
      </div>
      <div class="contact-card__items">
        <div class="contact-card__item">
          <el-icon><Message /></el-icon>
          <span>邮箱：2916812423@qq.com</span>
        </div>
        <div class="contact-card__item">
          <el-icon><Phone /></el-icon>
          <span>电话：86-15570822837</span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.dashboard-card {
  border: none;
  background: $card-bg-color;

  &__title {
    font-size: 14px;
    color: $muted-text-color;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  &__value {
    margin-top: 12px;
    font-size: 28px;
    font-weight: 600;
    color: $text-color;
  }
}

.login-summary {
  border: none;
  background: $card-bg-color;

  &__header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    color: $muted-text-color;
    font-size: 14px;
  }
}

.contact-card {
  border: none;
  background: $card-bg-color;
  display: flex;
  flex-direction: column;
  gap: 12px;

  &__header {
    display: flex;
    align-items: center;
    gap: 8px;
    color: $muted-text-color;
    font-size: 14px;
    margin-bottom: 4px;
  }

  &__items {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
  }

  &__item {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    color: $text-color;
    font-size: 14px;
  }
}
</style>
