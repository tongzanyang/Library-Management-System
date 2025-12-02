<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listBooks, createBook, updateBook, deleteBook } from '@/services/book'
import type { Book, BookPayload } from '@/types/book'
import BookFormDrawer from './components/BookFormDrawer.vue'
import { Plus, Search, View, Edit, Delete, Check, Close } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import dayjs from 'dayjs'
import { fetchBookDetail, updateBookDetail } from '@/services/bookDetail'
import type { BookDetail } from '@/types/bookDetail'
import utc from 'dayjs/plugin/utc'
import timezone from 'dayjs/plugin/timezone'

dayjs.extend(utc)
dayjs.extend(timezone)

const authStore = useAuthStore()

const loading = ref(false)
const formLoading = ref(false)
const drawerVisible = ref(false)
const books = ref<Book[]>([])
const total = ref(0)
const pagination = reactive({
  page: 1,
  size: 10,
})
const keyword = ref('')
const currentBook = ref<Book | null>(null)
const sortBy = ref('created_at')
const sortOrder = ref<'asc' | 'desc'>('desc')
const detailDrawerVisible = ref(false)
const detailLoading = ref(false)
const detailBook = ref<Book | null>(null)
const detailData = ref<BookDetail | null>(null)
const detailEditMode = ref(false)
const detailFormLoading = ref(false)
const detailForm = reactive<{ read_count: number; like_count: number; buy_count: number }>({
  read_count: 0,
  like_count: 0,
  buy_count: 0,
})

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

const formatPrice = (price: number | null | undefined) => {
  if (price === null || price === undefined) return '-'
  return `¥${Number(price).toFixed(2)}`
}

const fetchBooks = async () => {
  try {
    loading.value = true
    const response = await listBooks({
      page: pagination.page,
      size: pagination.size,
      keyword: keyword.value.trim() || undefined,
      sort_by: sortBy.value,
      order: sortOrder.value,
    })
    
    if (response && typeof response === 'object') {
      books.value = Array.isArray(response.items) ? response.items : []
      total.value = Number(response.total) || 0
    } else {
      books.value = []
      total.value = 0
    }
  } catch (error: any) {
    console.error('获取图书列表失败:', error)
    const message = error?.response?.data?.error || error?.message || '获取图书列表失败'
    ElMessage.error(message)
    books.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchBooks()
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.page = 1
  fetchBooks()
}

const handleCurrentChange = (page: number) => {
  pagination.page = page
  fetchBooks()
}

const handleSortChange = ({ prop, order }: { prop: string; order: string | null }) => {
  if (order) {
    sortBy.value = prop
    sortOrder.value = order === 'ascending' ? 'asc' : 'desc'
    fetchBooks()
  }
}

const handleCreate = () => {
  currentBook.value = null
  drawerVisible.value = true
}

const handleEdit = (book: Book) => {
  currentBook.value = { ...book }
  drawerVisible.value = true
}

const handleSubmit = async (payload: BookPayload) => {
  try {
    formLoading.value = true
    if (currentBook.value) {
      await updateBook(currentBook.value.book_id, payload)
      ElMessage.success('图书信息已更新')
    } else {
      await createBook(payload)
      ElMessage.success('图书已创建')
    }
    drawerVisible.value = false
    await fetchBooks()
  } catch (error: any) {
    console.error('保存图书失败:', error)
    const message = error?.response?.data?.error || error?.message || '操作失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    formLoading.value = false
  }
}

const handleDelete = async (book: Book) => {
  try {
    await ElMessageBox.confirm(`确定要删除图书「${book.book_name}」吗？`, '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning',
    })
    await deleteBook(book.book_id)
    ElMessage.success('图书已删除')
    await fetchBooks()
  } catch (error: any) {
    if (error !== 'cancel' && error !== 'close') {
      console.error('删除图书失败:', error)
      const message = error?.response?.data?.error || error?.message || '删除失败，请稍后重试'
      ElMessage.error(message)
    }
  }
}

const handleShowDetail = async (book: Book) => {
  detailBook.value = book
  detailDrawerVisible.value = true
  detailLoading.value = true
  detailData.value = null
  detailEditMode.value = false
  try {
    const data = await fetchBookDetail(book.book_id)
    detailData.value = data.detail
    // 如果后端返回的 book 包含最新信息，同步更新表格中的数据
    if (data.book && book.book_id === data.book.book_id) {
      const target = books.value.find((item) => item.book_id === data.book.book_id)
      if (target) {
        Object.assign(target, data.book)
      }
    }
  } catch (error: any) {
    console.error('获取图书详情失败:', error)
    const message = error?.response?.data?.error || error?.message || '获取图书详情失败'
    ElMessage.error(message)
    detailDrawerVisible.value = false
  } finally {
    detailLoading.value = false
  }
}

const startEditDetail = () => {
  if (!detailData.value) return
  detailForm.read_count = detailData.value.read_count
  detailForm.like_count = detailData.value.like_count
  detailForm.buy_count = detailData.value.buy_count
  detailEditMode.value = true
}

const cancelEditDetail = () => {
  detailEditMode.value = false
}

const submitEditDetail = async () => {
  if (!detailBook.value) return
  try {
    detailFormLoading.value = true
    const { detail } = await updateBookDetail(detailBook.value.book_id, {
      read_count: detailForm.read_count,
      like_count: detailForm.like_count,
      buy_count: detailForm.buy_count,
    })
    detailData.value = detail
    detailEditMode.value = false
    ElMessage.success('详情已更新')
  } catch (error: any) {
    const message = error?.response?.data?.error || error?.message || '更新详情失败'
    ElMessage.error(message)
  } finally {
    detailFormLoading.value = false
  }
}

onMounted(() => {
  fetchBooks()
})
</script>

<template>
  <div class="book-list-page">
    <el-card class="book-list-page__card">
      <div class="book-list-page__toolbar">
        <el-input
          v-model="keyword"
          placeholder="搜索书名、作者"
          clearable
          class="book-list-page__search"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button v-if="authStore.isAdmin" type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          新增图书
        </el-button>
      </div>
      
      <el-table
        :data="books"
        v-loading="loading"
        border
        stripe
        @sort-change="handleSortChange"
      >
        <el-table-column type="index" label="序号" width="80" align="center" :index="computeIndex" />
        <el-table-column
          prop="book_name"
          label="书名"
          min-width="200"
          sortable="custom"
        />
        <el-table-column
          prop="author"
          label="作者"
          min-width="150"
          sortable="custom"
        />
        <el-table-column
          prop="price"
          label="价格"
          width="120"
          align="right"
          sortable="custom"
        >
          <template #default="{ row }">
            {{ formatPrice(row.price) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" show-overflow-tooltip />
        <el-table-column
          prop="created_at"
          label="创建时间"
          width="180"
          sortable="custom"
        >
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column
          prop="updated_at"
          label="更新时间"
          width="180"
          sortable="custom"
        >
          <template #default="{ row }">
            {{ formatDate(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" align="center" fixed="right">
          <template #default="{ row }">
            <div class="action-buttons">
              <el-button type="primary" text size="small" @click="handleShowDetail(row)">
                <el-icon><View /></el-icon>
                详情
              </el-button>
              <template v-if="authStore.isAdmin">
                <el-button type="primary" text size="small" @click="handleEdit(row)">
                  <el-icon><Edit /></el-icon>
                  编辑
                </el-button>
                <el-button type="danger" text size="small" @click="handleDelete(row)">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </template>
            </div>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="book-list-page__pagination">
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

    <BookFormDrawer
      v-if="authStore.isAdmin"
      v-model="drawerVisible"
      :book="currentBook"
      :loading="formLoading"
      @submit="handleSubmit"
    />

    <el-drawer
      v-model="detailDrawerVisible"
      title="图书详情"
      size="420px"
      :close-on-click-modal="false"
    >
      <el-skeleton v-if="detailLoading" :rows="6" animated />
      <template v-else>
        <div v-if="detailBook" class="detail-section">
          <h3>{{ detailBook.book_name }}</h3>
          <p class="detail-section__subtitle">
            {{ detailBook.author }} · {{ formatPrice(detailBook.price) }}
          </p>
        </div>
        <div v-if="authStore.isAdmin && detailData" class="detail-actions">
          <el-button v-if="!detailEditMode" type="primary" @click="startEditDetail">
            <el-icon><Edit /></el-icon>
            编辑详情
          </el-button>
          <template v-else>
            <el-button type="success" :loading="detailFormLoading" @click="submitEditDetail">
              <el-icon><Check /></el-icon>
              保存
            </el-button>
            <el-button type="warning" :disabled="detailFormLoading" @click="cancelEditDetail">
              <el-icon><Close /></el-icon>
              取消
            </el-button>
          </template>
        </div>

        <template v-if="detailData">
          <el-form v-if="detailEditMode" label-width="100px">
            <el-form-item label="阅读量">
              <el-input-number v-model="detailForm.read_count" :min="0" :step="1" />
            </el-form-item>
            <el-form-item label="点赞数">
              <el-input-number v-model="detailForm.like_count" :min="0" :step="1" />
            </el-form-item>
            <el-form-item label="购买数">
              <el-input-number v-model="detailForm.buy_count" :min="0" :step="1" />
            </el-form-item>
            <el-form-item label="更新时间">
              {{ formatDate(detailData.updated_at || null) }}
            </el-form-item>
          </el-form>
          <el-descriptions v-else :column="1" border size="large">
            <el-descriptions-item label="阅读量">
              {{ detailData.read_count }}
            </el-descriptions-item>
            <el-descriptions-item label="点赞数">
              {{ detailData.like_count }}
            </el-descriptions-item>
            <el-descriptions-item label="购买数">
              {{ detailData.buy_count }}
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">
              {{ formatDate(detailData.created_at || null) }}
            </el-descriptions-item>
            <el-descriptions-item label="更新时间">
              {{ formatDate(detailData.updated_at || null) }}
            </el-descriptions-item>
          </el-descriptions>
        </template>
        <el-empty v-else description="暂无详情数据" />
      </template>
    </el-drawer>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/variables' as *;

.book-list-page {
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

  .detail-section {
    margin-bottom: 16px;

    h3 {
      margin: 0;
      font-size: 20px;
      color: $text-color;
    }

    &__subtitle {
      margin: 4px 0 0;
      color: $muted-text-color;
    }
  }

  .detail-actions {
    margin-bottom: 12px;
    display: flex;
    gap: 8px;
    flex-wrap: nowrap;
  }

  .action-buttons {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    flex-wrap: nowrap;
  }

}
</style>
