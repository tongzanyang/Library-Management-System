<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import type { User, UserPayload } from '@/types/user'

const props = withDefaults(
  defineProps<{
    modelValue: boolean
    loading: boolean
    user?: User | null
    allowRoleEdit?: boolean
  }>(),
  {
    loading: false,
    user: null,
    allowRoleEdit: true,
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'submit', payload: UserPayload): void
}>()

const formRef = ref<FormInstance>()

const formState = reactive<UserPayload>({
  username: '',
  email: '',
  password: '',
  user_type: 1,
})

const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '邮箱格式不正确', trigger: ['blur', 'change'] },
  ],
  password: [
    {
      validator: (_, value, callback) => {
        if (!props.user && !value) {
          callback(new Error('请输入密码'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

const allowRoleEdit = computed(() => props.allowRoleEdit)
const title = computed(() => (props.user ? '编辑用户' : '新增用户'))

watch(
  () => props.user,
  (user) => {
    if (user) {
      formState.username = user.username
      formState.email = user.email
      formState.user_type = user.user_type
      formState.password = ''
    } else {
      formState.username = ''
      formState.email = ''
      formState.user_type = 1
      formState.password = ''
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
    const payload: UserPayload = {
      username: formState.username,
      email: formState.email,
      user_type: formState.user_type,
    }
    if (formState.password) {
      payload.password = formState.password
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
      <el-form-item label="用户名" prop="username">
        <el-input v-model="formState.username" placeholder="请输入用户名" />
      </el-form-item>
      <el-form-item label="邮箱" prop="email">
        <el-input v-model="formState.email" placeholder="请输入邮箱" />
      </el-form-item>
      <el-form-item v-if="!user" label="密码" prop="password">
        <el-input v-model="formState.password" type="password" placeholder="请输入密码" show-password />
      </el-form-item>
      <el-form-item v-else label="新密码" prop="password">
        <el-input v-model="formState.password" type="password" placeholder="留空则不修改密码" show-password />
      </el-form-item>
      <el-form-item v-if="allowRoleEdit" label="角色" prop="user_type">
        <el-radio-group v-model="formState.user_type">
          <el-radio-button :label="0">管理员</el-radio-button>
          <el-radio-button :label="1">普通用户</el-radio-button>
        </el-radio-group>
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

