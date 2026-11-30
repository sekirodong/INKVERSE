<template>
  <div class="admin-login-page song-canvas">
    <div class="song-card login-card">
      <div class="login-header">
        <span class="song-seal login-seal">司墨</span>
        <h2 class="login-title">墨见浮生 · 管理台</h2>
        <p class="login-subtitle">RBAC 权限与用户治理中心</p>
      </div>

      <el-form :model="loginForm" :rules="rules" ref="loginFormRef" label-position="top">
        <el-form-item label="管理员账号" prop="username">
          <el-input
            v-model="loginForm.username"
            placeholder="请输入管理员用户名"
            prefix-icon="User"
            size="large"
          />
        </el-form-item>
        <el-form-item label="登录密码" prop="password">
          <el-input
            v-model="loginForm.password"
            type="password"
            show-password
            placeholder="请输入密码"
            prefix-icon="Lock"
            size="large"
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        <el-form-item class="submit-item">
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            @click="handleLogin"
            class="login-submit-btn"
          >
            登录管理台
          </el-button>
        </el-form-item>
      </el-form>

      <div class="login-footer">
        <button type="button" class="back-home-link" @click="router.push('/dashboard')">
          ← 返回墨见浮生前台
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const loginFormRef = ref()
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

const handleLogin = async () => {
  try {
    await loginFormRef.value.validate()
    loading.value = true

    await authStore.login(loginForm.username, loginForm.password)

    ElMessage.success('登录成功')
    router.push('/admin/dashboard')
  } catch (error: any) {
    ElMessage.error(error.message || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.admin-login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 1.25rem;
}

.login-card {
  width: 100%;
  max-width: 410px;
  padding: 2.25rem 2rem 1.75rem;
}

.login-header {
  text-align: center;
  margin-bottom: 1.75rem;
  padding-bottom: 1.25rem;
  border-bottom: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
}

.login-seal {
  font-size: 11px;
  padding: 3px 8px;
  margin-bottom: 0.65rem;
}

.login-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1.4rem;
  font-weight: 600;
  letter-spacing: 0.12em;
  color: var(--text-primary, #1f2326);
  margin: 0;
}

.login-subtitle {
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  margin: 0.4rem 0 0;
}

.submit-item {
  margin-top: 1.25rem;
  margin-bottom: 0;
}

.login-submit-btn {
  width: 100%;
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  letter-spacing: 0.14em;
}

.login-footer {
  margin-top: 1.25rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  text-align: center;
}

.back-home-link {
  background: none;
  border: none;
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  cursor: pointer;
  transition: color 0.2s ease;
}

.back-home-link:hover {
  color: var(--brand-celadon, #4f7267);
}
</style>
