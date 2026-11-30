<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { User, Mail, ArrowRight, Lock, Key, Eye, EyeOff, Loader2 } from 'lucide-vue-next'
import VirtualMascot from '../components/VirtualMascot.vue'
import { useAuthStore } from '../stores/auth'
import { useToast } from '../composables/useToast'
import { useRequestDeduplication } from '../composables/useRequestDeduplication'
import { handleApiError } from '../utils/errorHandler'

const router = useRouter()
const authStore = useAuthStore()
const { showError, showSuccess } = useToast()
const { executeRequest, isPending } = useRequestDeduplication()

// Form state management
const formData = ref({
  username: '',
  email: '',
  emailCode: '',
  password: '',
  confirmPassword: '',
})

// UI state
const showPassword = ref(false)
const error = ref('')
const countdown = ref(0)
const loading = ref(false)

let countdownTimer: number | null = null

const startCountdown = () => {
  countdown.value = 60
  countdownTimer = window.setInterval(() => {
    countdown.value--
    if (countdown.value <= 0 && countdownTimer) {
      clearInterval(countdownTimer)
      countdownTimer = null
    }
  }, 1000)
}

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
})

const handleSendEmailCode = async () => {
  if (!formData.value.email.trim()) {
    error.value = '请先输入邮箱地址'
    showError(error.value)
    return
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.value.email)) {
    error.value = '请输入有效的邮箱地址'
    showError(error.value)
    return
  }

  error.value = ''

  await executeRequest('send-email-code', async () => {
    try {
      const { authApi } = await import('../services/authApi')
      const response = await authApi.sendEmailCode({
        email: formData.value.email,
        purpose: 'register',
      })

      if (response.ok) {
        startCountdown()
        showSuccess('验证码已发送，请查收邮件')
      } else {
        const errorMessage = handleApiError(response)
        error.value = errorMessage
        showError(errorMessage)
      }
    } catch (err) {
      console.error('Send email code error:', err)
      const errorMessage = handleApiError(err)
      error.value = errorMessage
      showError(errorMessage)
    }
  })
}

const validateForm = (): boolean => {
  error.value = ''

  if (!formData.value.username.trim()) {
    error.value = '请输入您的雅号（用户名）'
    return false
  }

  if (!formData.value.email.trim()) {
    error.value = '请输入邮箱地址'
    return false
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.value.email)) {
    error.value = '请输入有效的邮箱地址'
    return false
  }

  if (!formData.value.emailCode.trim()) {
    error.value = '请输入邮箱验证码'
    return false
  }

  if (!formData.value.password) {
    error.value = '请设定登录密码'
    return false
  }

  if (formData.value.password.length < 6) {
    error.value = '密码长度需不少于6位'
    return false
  }

  if (formData.value.password !== formData.value.confirmPassword) {
    error.value = '两次输入的密码不一致'
    return false
  }

  return true
}

const handleSubmit = async () => {
  if (!validateForm()) {
    return
  }

  await executeRequest('register', async () => {
    loading.value = true
    error.value = ''

    try {
      const response = await authStore.register({
        username: formData.value.username,
        email: formData.value.email,
        password: formData.value.password,
        email_code: formData.value.emailCode,
      })

      if (response.ok && response.data) {
        showSuccess('注册成功，欢迎加入！')

        const redirectPath = router.currentRoute.value.query.redirect as string
        if (redirectPath && redirectPath !== '/login' && redirectPath !== '/register') {
          router.push(redirectPath)
        } else {
          router.push({ name: 'Dashboard' })
        }
      } else {
        const errorMessage = handleApiError(response)
        error.value = errorMessage
        showError(errorMessage)
      }
    } catch (err) {
      console.error('Registration error:', err)
      const errorMessage = handleApiError(err)
      error.value = errorMessage
      showError(errorMessage)
    } finally {
      loading.value = false
    }
  })
}

const switchToLogin = () => {
  router.push({ name: 'Login' })
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center p-4 sm:p-6 song-canvas">
    <div class="w-full max-w-md song-card px-6 sm:px-9 py-8 sm:py-9 animate-in">
      <!-- Header -->
      <div class="flex flex-col items-center mb-6 pb-5 border-b border-ink/10">
        <VirtualMascot
          size="small"
          position="relative"
          :enable-interaction="true"
          :show-bubble="true"
          eyelid-top="53.7%"
          eyelid-left="50.1%"
          eyelid-width="46.5px"
          eyelid-height="14px"
          eyelid-gap="11px"
          single-eyelid-width="66.5px"
        />
        <div class="flex items-center gap-2 mt-4">
          <span class="song-seal text-[11px] px-1.5 py-0.5" aria-hidden="true">缘</span>
          <h1 class="text-2xl font-ink font-semibold text-ink tracking-widest">结缘注册</h1>
        </div>
        <p class="text-xs text-ink-soft mt-1.5">立一纸雅号，入墨见浮生之境</p>
      </div>

      <!-- Form -->
      <form @submit.prevent="handleSubmit" class="space-y-3.5">
        <!-- Username -->
        <div class="space-y-1">
          <label for="reg-username" class="block text-xs font-medium text-ink-muted">雅号（用户名）</label>
          <div class="relative group">
            <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
              <User :size="16" />
            </div>
            <input
              id="reg-username"
              v-model="formData.username"
              type="text"
              placeholder="请输入您的雅号"
              class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-4 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
            />
          </div>
        </div>

        <!-- Email -->
        <div class="space-y-1">
          <label for="reg-email" class="block text-xs font-medium text-ink-muted">邮箱地址</label>
          <div class="relative group">
            <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
              <Mail :size="16" />
            </div>
            <input
              id="reg-email"
              v-model="formData.email"
              type="email"
              placeholder="请输入您的邮箱"
              class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-4 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
            />
          </div>
        </div>

        <!-- Email Verification Code -->
        <div class="space-y-1">
          <label for="reg-code" class="block text-xs font-medium text-ink-muted">邮箱验证码</label>
          <div class="flex gap-2.5">
            <div class="relative group flex-1">
              <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
                <Key :size="16" />
              </div>
              <input
                id="reg-code"
                v-model="formData.emailCode"
                type="text"
                placeholder="输入验证码"
                class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-3 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
              />
            </div>
            <button
              type="button"
              :disabled="countdown > 0"
              @click="handleSendEmailCode"
              class="px-3.5 rounded-xl text-xs font-medium transition-colors whitespace-nowrap min-w-[96px]"
              :class="countdown > 0
                ? 'bg-paper-muted text-ink-soft border border-ink/10 cursor-not-allowed'
                : 'bg-bamboo text-white hover:bg-bamboo/90 cursor-pointer'"
            >
              {{ countdown > 0 ? `${countdown}s 后重试` : '发送验证' }}
            </button>
          </div>
        </div>

        <!-- Password -->
        <div class="space-y-1">
          <label for="reg-password" class="block text-xs font-medium text-ink-muted">设定密码</label>
          <div class="relative group">
            <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
              <Lock :size="16" />
            </div>
            <input
              id="reg-password"
              v-model="formData.password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请输入登录密码"
              class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-10 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
            />
            <button
              type="button"
              @click="showPassword = !showPassword"
              aria-label="切换密码可见性"
              class="absolute right-3 top-1/2 -translate-y-1/2 text-ink-soft hover:text-ink cursor-pointer p-1"
            >
              <EyeOff v-if="showPassword" :size="16" />
              <Eye v-else :size="16" />
            </button>
          </div>
        </div>

        <!-- Confirm Password -->
        <div class="space-y-1">
          <label for="reg-confirm" class="block text-xs font-medium text-ink-muted">确认密码</label>
          <div class="relative group">
            <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
              <Lock :size="16" />
            </div>
            <input
              id="reg-confirm"
              v-model="formData.confirmPassword"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请再次输入密码"
              class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-4 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
            />
          </div>
        </div>

        <!-- Error -->
        <Transition name="fade">
          <div v-if="error" role="alert" class="text-xs text-rouge text-center bg-rouge/10 border border-rouge/20 px-3 py-2 rounded-xl">
            {{ error }}
          </div>
        </Transition>

        <!-- Submit -->
        <button
          type="submit"
          :disabled="loading"
          class="w-full bg-rouge text-white font-ink tracking-widest text-sm py-3 rounded-xl flex items-center justify-center gap-2 hover:bg-rouge/90 transition-colors mt-2 group cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Loader2 v-if="loading" :size="16" class="animate-spin" />
          <span v-else>确认结缘</span>
          <ArrowRight v-if="!loading" :size="16" class="group-hover:translate-x-0.5 transition-transform" />
        </button>
      </form>

      <!-- Footer -->
      <div class="mt-6 pt-5 border-t border-ink/10 text-center">
        <p class="text-xs text-ink-soft">
          已有账号？
          <button
            type="button"
            @click="switchToLogin"
            class="text-ink font-medium cursor-pointer hover:text-rouge hover:underline ml-1"
          >
            返回登录
          </button>
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.animate-in {
  animation: slideIn 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.fade-enter-active {
  animation: shake 0.4s cubic-bezier(0.4, 0, 0.2, 1), fadeIn 0.25s ease;
}

.fade-leave-active {
  transition: all 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  20%, 60% { transform: translateX(-4px); }
  40%, 80% { transform: translateX(4px); }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
</style>
