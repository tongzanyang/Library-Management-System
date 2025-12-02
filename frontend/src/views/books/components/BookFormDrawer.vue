<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import type { Book, BookPayload } from '@/types/book'

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    loading: boolean
    book?: Book | null
  }>(),
  {
    loading: false,
    book: null,
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'submit', payload: BookPayload): void
}>()

const formRef = ref<FormInstance>()

const formState = reactive<BookPayload>({
  book_name: '',
  author: '',
  price: null,
  remark: '',
})

const rules: FormRules = {
  book_name: [{ required: true, message: '请输入书名', trigger: 'blur' }],
  author: [{ required: true, message: '请输入作者', trigger: 'blur' }],
  price: [
    { required: true, message: '请输入价格', trigger: 'blur' },
    {
      type: 'number',
      min: 0,
      message: '价格不能为负数',
      trigger: ['blur', 'change'],
    },
  ],
}

const title = computed(() => (props.book ? '编辑图书' : '新增图书'))

watch(
  () => props.book,
  (book) => {
    if (book) {
      formState.book_name = book.book_name
      formState.author = book.author
      formState.price = book.price
      formState.remark = book.remark || ''
    } else {
      formState.book_name = ''
      formState.author = ''
      formState.price = null
      formState.remark = ''
    }
  },
  { immediate: true },
)

const handleClose = () => {
  emit('update:modelValue', false)
}

const handleSubmit = () => {
  formRef.value?.validate((valid) => {
    if (!valid) return
    const payload: BookPayload = {
      book_name: formState.book_name,
      author: formState.author,
      price: formState.price,
      remark: formState.remark || null,
    }
    emit('submit', payload)
  })
}
</script>

<template>
  <el-drawer
    :model-value="modelValue"
    :title="title"
    size="420px"
    :close-on-click-modal="false"
    @close="handleClose"
  >
    <el-form ref="formRef" :model="formState" :rules="rules" label-width="90px">
      <el-form-item label="书名" prop="book_name">
        <el-input v-model="formState.book_name" placeholder="请输入书名" />
      </el-form-item>
      <el-form-item label="作者" prop="author">
        <el-input v-model="formState.author" placeholder="请输入作者" />
      </el-form-item>
      <el-form-item label="价格" prop="price">
        <el-input-number
          v-model="formState.price"
          :min="0"
          :precision="2"
          :step="0.01"
          placeholder="请输入价格"
          style="width: 100%"
        />
      </el-form-item>
      <el-form-item label="备注" prop="remark">
        <el-input
          v-model="formState.remark"
          type="textarea"
          :rows="4"
          placeholder="请输入备注（可选）"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="drawer-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button type="primary" :loading="loading" @click="handleSubmit">保存</el-button>
      </div>
    </template>
  </el-drawer>
</template>

<style scoped lang="scss">
.drawer-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>

