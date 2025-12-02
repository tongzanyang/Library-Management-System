<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listUsers, createUser, updateUser, deleteUser } from '@/services/user'
import type { User, UserPayload } from '@/types/user'
import UserFormDrawer from './components/UserFormDrawer.vue'
import { Plus, Search, Edit, Delete } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import timezone from 'dayjs/plugin/timezone'

dayjs.extend(utc)
dayjs.extend(timezone)

const authStore = useAuthStore()

const loading = ref(false)
const formLoading = ref(false)
const drawerVisible = ref(false)
const users = ref<User[]>([])
const total = ref(0)
const pagination = reactive({
  page: 1,
  size: 10,
})
const keyword = ref('')
const currentUser = ref<User | null>(null)

const allowRoleEdit = computed(() => authStore.isAdmin)

const computeIndex = (index: number) => (pagination.page - 1) * pagination.size + index + 1

const formatDate = (value: string | null) => {
  if (!value) return '-'
  try {
    // 数据库存储的是UTC时间，需要转换为北京时间（UTC+8）
    // 使用 dayjs.utc() 解析UTC时间，然后用 .local() 转换为本地时间
    let date = dayjs.utc(value).local()
    
    // 如果解析失败，尝试直接解析（可能已经是本地时间格式）
    if (!date.isValid()) {
      date = dayjs(value)
      if (!date.isValid()) {
        // 如果还是失败，尝试替换 T 为空格再解析
        const date2 = dayjs(value.replace('T', ' '))
        if (date2.isValid()) {
          return date2.format('YYYY-MM-DD HH:mm:ss')
        }
        return value
      }
    }
    
    // 格式化为 YYYY-MM-DD HH:mm:ss 格式（北京时间）
    return date.format('YYYY-MM-DD HH:mm:ss')
  } catch {
    return value
  }
}

const fetchUsers = async () => {
  try {
    loading.value = true
    const response = await listUsers({
      page: pagination.page,
      size: pagination.size,
      keyword: keyword.value.trim() || undefined,
    })
    
    if (response && typeof response === 'object') {
      users.value = Array.isArray(response.items) ? response.items : []
      total.value = Number(response.total) || 0
    } else {
      users.value = []
      total.value = 0
    }
  } catch (error: any) {
    console.error('获取用户列表失败:', error)
    const message = error?.response?.data?.error || error?.message || '获取用户列表失败'
    ElMessage.error(message)
    users.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchUsers()
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.page = 1
  fetchUsers()
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  fetchUsers()
}

const handleCreate = () => {
  currentUser.value = null
  drawerVisible.value = true
}

const handleEdit = (user: User) => {
  currentUser.value = { ...user }
  drawerVisible.value = true
}

const handleSubmit = async (payload: UserPayload) => {
  try {
    formLoading.value = true
    if (currentUser.value) {
      await updateUser(currentUser.value.id, payload)
      ElMessage.success('用户信息已更新')
    } else {
      await createUser(payload)
      ElMessage.success('用户已创建')
    }
    drawerVisible.value = false
    await fetchUsers()
  } catch (error: any) {
    console.error('保存用户失败:', error)
    const message = error?.response?.data?.error || error?.message || '操作失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    formLoading.value = false
  }
}

const handleDelete = async (user: User) => {
  try {
    await ElMessageBox.confirm(`确定要删除用户「${user.username}」吗？`, '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await deleteUser(user.id)
    ElMessage.success('用户已删除')
    await fetchUsers()
  } catch (error: any) {
    if (error !== 'cancel' && error !== 'close') {
      console.error('删除用户失败:', error)
      const message = error?.response?.data?.error || error?.message || '删除失败，请稍后重试'
      ElMessage.error(message)
    }
  }
}

onMounted(() => {
  fetchUsers()
})
</script>

<template>
  <div class="user-list-page">
    <el-card class="user-list-page__card">
      <div class="user-list-page__toolbar">
        <el-input
          v-model="keyword"
          placeholder="搜索用户名、邮箱"
          clearable
          class="user-list-page__search"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button v-if="authStore.isAdmin" type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          新增用户
        </el-button>
      </div>
      
      <el-table :data="users" v-loading="loading" border stripe>
        <el-table-column type="index" label="序号" width="80" align="center" :index="computeIndex" />
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column prop="email" label="邮箱" min-width="200" />
        <el-table-column label="角色" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.user_type === 0 ? 'danger' : 'success'">
              {{ row.user_type === 0 ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column v-if="authStore.isAdmin" label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" text size="small" @click="handleEdit(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button type="danger" text size="small" @click="handleDelete(row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="user-list-page__pagination">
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

    <UserFormDrawer
      v-if="authStore.isAdmin"
      v-model="drawerVisible"
      :user="currentUser"
      :loading="formLoading"
      :allow-role-edit="allowRoleEdit"
      @submit="handleSubmit"
    />
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.user-list-page {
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
