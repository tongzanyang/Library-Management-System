<script setup lang="ts">
import { reactive, ref } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { useRoute, useRouter } from 'vue-router'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const formRef = ref<FormInstance>()
const formState = reactive({
  username: '',
  password: '',
})

const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const loading = ref(false)

const handleSubmit = () => {
  formRef.value?.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      await authStore.login({
        username: formState.username,
        password: formState.password,
      })
      const redirect = (route.query.redirect as string | undefined) ?? '/dashboard'
      router.replace(redirect)
      ElMessage.success('登录成功')
    } catch (error: any) {
      const message = error?.response?.data?.error ?? '登录失败，请检查用户名或密码'
      ElMessage.error(message)
    } finally {
      loading.value = false
    }
  })
}
</script>

<template>
  <div class="login-page">
    <el-card class="login-card">
      <div class="login-card__header">
        <h2>故河识书系统</h2>
        <p>请登录后继续</p>
      </div>
      <el-form ref="formRef" :model="formState" :rules="rules" label-width="0px">
        <el-form-item prop="username">
          <el-input v-model="formState.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="formState.password" type="password" placeholder="密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" class="login-card__submit" @click="handleSubmit">
            登录
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
@use 'sass:color';
@use '@/styles/variables' as *;

.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(
    135deg,
    color.adjust($sidebar-bg-color, $lightness: 10%),
    $app-bg-color
  );
  padding: 24px;
}

.login-card {
  width: 360px;
  border: none;
  box-shadow: 0 20px 45px rgba(15, 23, 42, 0.15);
  border-radius: 16px;

  &__header {
    text-align: center;
    margin-bottom: 24px;

    h2 {
      margin: 0;
      font-size: 24px;
      color: $text-color;
    }

    p {
      margin: 8px 0 0;
      color: $muted-text-color;
      font-size: 14px;
    }
  }

  &__submit {
    width: 100%;
  }
}
</style>

