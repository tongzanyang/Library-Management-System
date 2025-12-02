<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { listLoginHistory } from '@/services/loginHistory'
import type { LoginHistory } from '@/types/loginHistory'
import { Search } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import timezone from 'dayjs/plugin/timezone'

dayjs.extend(utc)
dayjs.extend(timezone)

const loading = ref(false)
const records = ref<LoginHistory[]>([])
const total = ref(0)
const pagination = reactive({ page: 1, size: 10 })
const keyword = ref('')

const computeIndex = (index: number) => (pagination.page - 1) * pagination.size + index + 1

const formatDate = (value: string | null) => {
  if (!value) return '-'
  try {
    return dayjs.utc(value).local().format('YYYY-MM-DD HH:mm:ss')
  } catch {
    return value
  }
}

const fetchData = async () => {
  try {
    loading.value = true
    const data = await listLoginHistory({
      page: pagination.page,
      size: pagination.size,
      keyword: keyword.value.trim() || undefined,
    })
    records.value = data.items || []
    total.value = Number(data.total) || 0
  } catch (error: any) {
    const message = error?.response?.data?.error || error?.message || '获取登录历史失败'
    ElMessage.error(message)
    records.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.page = 1
  fetchData()
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<template>
  <div class="login-history-page">
    <el-card class="login-history-page__card">
      <div class="login-history-page__toolbar">
        <el-input
          v-model="keyword"
          placeholder="搜索用户名"
          clearable
          class="login-history-page__search"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
      </div>

      <el-table :data="records" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="80" align="center" :index="computeIndex" />
        <el-table-column prop="visit_id" label="访问编号" min-width="280" />
        <el-table-column prop="username" label="用户名称" width="160" />
        <el-table-column prop="ip_address" label="登录地址" width="160" />
        <el-table-column label="用户类型" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.user_type === 0 ? 'danger' : 'success'">
              {{ row.user_type === 0 ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="login_time" label="登录日期" width="200">
          <template #default="{ row }">{{ formatDate(row.login_time) }}</template>
        </el-table-column>
      </el-table>

      <div class="login-history-page__pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
  </div>
}</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.login-history-page {
  &__card {
    border: none;
    box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  }

  &__toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
    gap: 16px;
  }

  &__search {
    max-width: 320px;
  }

  &__pagination {
    margin-top: 16px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
