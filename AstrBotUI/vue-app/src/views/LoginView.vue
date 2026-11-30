<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Mail, ArrowRight, Lock, Eye, EyeOff, Loader2, KeyRound } from 'lucide-vue-next'
import VirtualMascot from '../components/VirtualMascot.vue'
import { useAuthStore } from '../stores/auth'
import { useToast } from '../composables/useToast'
import { useRequestDeduplication } from '../composables/useRequestDeduplication'
import { handleApiError } from '../utils/errorHandler'
import { authApi } from '../services/authApi'

const router = useRouter()
const authStore = useAuthStore()
const { showError, showSuccess } = useToast()
const { executeRequest, isPending } = useRequestDeduplication()

// Login type: 'password' or 'emailCode'
const loginType = ref<'password' | 'emailCode'>('password')

// Form state management
const formData = ref({
  email: '',
  password: '',
  emailCode: '',
})

// UI state
const showPassword = ref(false)
const error = ref('')
const loading = ref(false)

// Email code state
const sendingCode = ref(false)
const countdown = ref(0)
const countdownTimer = ref<number | null>(null)

// Computed
const canSendCode = computed(() => {
  return countdown.value === 0 && !sendingCode.value && formData.value.email.trim() !== ''
})

// Form validation
const validateForm = (): boolean => {
  error.value = ''

  if (!formData.value.email.trim()) {
    error.value = '请输入邮箱地址'
    return false
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.value.email)) {
    error.value = '请输入有效的邮箱地址'
    return false
  }

  if (loginType.value === 'password') {
    if (!formData.value.password) {
      error.value = '请输入登录密码'
      return false
    }
  } else {
    if (!formData.value.emailCode.trim()) {
      error.value = '请输入邮箱验证码'
      return false
    }
    if (formData.value.emailCode.length !== 6) {
      error.value = '验证码应为6位数字'
      return false
    }
  }

  return true
}

// Send email verification code
const sendEmailCode = async () => {
  if (!formData.value.email.trim()) {
    showError('请先输入邮箱地址')
    return
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(formData.value.email)) {
    showError('请输入有效的邮箱地址')
    return
  }

  sendingCode.value = true
  error.value = ''

  try {
    const response = await authApi.sendEmailCode({
      email: formData.value.email,
      purpose: 'login',
    })

    if (response.ok) {
      showSuccess('验证码已发送到您的邮箱')

      countdown.value = 60
      countdownTimer.value = window.setInterval(() => {
        countdown.value--
        if (countdown.value <= 0) {
          if (countdownTimer.value) {
            clearInterval(countdownTimer.value)
            countdownTimer.value = null
          }
        }
      }, 1000)
    } else {
      showError(response.error || '发送验证码失败')
    }
  } catch (err: any) {
    console.error('Send code error:', err)
    const errorMessage = err.message || '发送验证码失败，请稍后重试'
    showError(errorMessage)
  } finally {
    sendingCode.value = false
  }
}

// Handle login submission
const handleSubmit = async () => {
  if (!validateForm()) {
    return
  }

  await executeRequest('login', async () => {
    loading.value = true
    error.value = ''

    try {
      let response

      if (loginType.value === 'password') {
        response = await authStore.login({
          email: formData.value.email,
          password: formData.value.password,
        })
      } else {
        response = await authStore.loginWithEmailCode({
          email: formData.value.email,
          email_code: formData.value.emailCode,
        })
      }

      if (response.ok && response.data) {
        showSuccess('登录成功，欢迎回来！')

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
      console.error('Login error:', err)
      const errorMessage = handleApiError(err)
      error.value = errorMessage
      showError(errorMessage)
    } finally {
      loading.value = false
    }
  })
}

const switchToRegister = () => {
  router.push({ name: 'Register' })
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center p-4 sm:p-6 song-canvas">
    <div class="w-full max-w-md song-card px-6 sm:px-9 py-8 sm:py-10 animate-in">
      <!-- Header -->
      <div class="flex flex-col items-center mb-7 pb-5 border-b border-ink/10">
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
          <span class="song-seal text-[11px] px-1.5 py-0.5" aria-hidden="true">墨</span>
          <h1 class="text-2xl sm:text-[26px] font-ink font-semibold text-ink tracking-widest">墨缘由此起</h1>
        </div>
        <p class="text-xs text-ink-soft mt-1.5">登录墨见浮生，续写今日心境</p>
      </div>

      <!-- Login Type Tabs -->
      <div class="grid grid-cols-2 gap-1.5 mb-6 bg-paper-muted/80 border border-ink/10 rounded-xl p-1">
        <button
          type="button"
          @click="loginType = 'password'"
          :class="[
            'py-2 px-3 rounded-lg text-xs sm:text-sm font-ink tracking-wider transition-all cursor-pointer flex items-center justify-center gap-1.5',
            loginType === 'password'
              ? 'bg-paper-card text-ink font-semibold border border-ink/10 shadow-sm'
              : 'text-ink-soft hover:text-ink'
          ]"
        >
          <Lock :size="15" />
          <span>密码登录</span>
        </button>
        <button
          type="button"
          @click="loginType = 'emailCode'"
          :class="[
            'py-2 px-3 rounded-lg text-xs sm:text-sm font-ink tracking-wider transition-all cursor-pointer flex items-center justify-center gap-1.5',
            loginType === 'emailCode'
              ? 'bg-paper-card text-ink font-semibold border border-ink/10 shadow-sm'
              : 'text-ink-soft hover:text-ink'
          ]"
        >
          <KeyRound :size="15" />
          <span>验证码登录</span>
        </button>
      </div>

      <!-- Form -->
      <form @submit.prevent="handleSubmit" class="space-y-4">
        <!-- Email -->
        <div class="space-y-1.5">
          <label for="login-email" class="block text-xs font-medium text-ink-muted">邮箱地址</label>
          <div class="relative group">
            <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
              <Mail :size="16" />
            </div>
            <input
              id="login-email"
              v-model="formData.email"
              type="email"
              placeholder="请输入您的邮箱"
              class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-4 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
            />
          </div>
        </div>

        <!-- Password Login Fields -->
        <template v-if="loginType === 'password'">
          <div class="space-y-1.5">
            <label for="login-password" class="block text-xs font-medium text-ink-muted">登录密码</label>
            <div class="relative group">
              <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
                <Lock :size="16" />
              </div>
              <input
                id="login-password"
                v-model="formData.password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="请输入密码"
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
        </template>

        <!-- Email Code Login Fields -->
        <template v-else>
          <div class="space-y-1.5">
            <label for="login-code" class="block text-xs font-medium text-ink-muted">邮箱验证码</label>
            <div class="flex gap-2.5">
              <div class="relative group flex-1">
                <div class="absolute left-3.5 top-1/2 -translate-y-1/2 text-ink-soft group-focus-within:text-bamboo transition-colors">
                  <KeyRound :size="16" />
                </div>
                <input
                  id="login-code"
                  v-model="formData.emailCode"
                  type="text"
                  placeholder="6位数字验证码"
                  class="w-full bg-paper border border-ink/15 focus:border-bamboo focus:bg-paper-card rounded-xl py-2.5 pl-10 pr-3 outline-none transition-colors text-sm text-ink placeholder:text-ink-soft/70"
                  maxlength="6"
                />
              </div>
              <button
                type="button"
                @click="sendEmailCode"
                :disabled="!canSendCode"
                class="px-3.5 py-2.5 bg-bamboo text-white text-xs font-medium rounded-xl hover:bg-bamboo/90 transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap min-w-[96px]"
              >
                <Loader2 v-if="sendingCode" :size="14" class="animate-spin mx-auto" />
                <span v-else-if="countdown > 0">{{ countdown }}s 后重试</span>
                <span v-else>获取验证码</span>
              </button>
            </div>
            <p class="text-[11px] text-ink-soft">验证码将发送至您的邮箱，5 分钟内有效</p>
          </div>
        </template>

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
          class="w-full bg-ink text-paper-card font-ink tracking-widest text-sm py-3 rounded-xl flex items-center justify-center gap-2 hover:bg-ink/90 transition-colors mt-2 group cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Loader2 v-if="loading" :size="16" class="animate-spin" />
          <span v-else>开启墨境之旅</span>
          <ArrowRight v-if="!loading" :size="16" class="group-hover:translate-x-0.5 transition-transform" />
        </button>
      </form>

      <!-- Footer -->
      <div class="mt-6 pt-5 border-t border-ink/10 text-center">
        <p class="text-xs text-ink-soft">
          还没有账号？
          <button
            type="button"
            @click="switchToRegister"
            class="text-rouge font-medium cursor-pointer hover:underline ml-1"
          >
            在此结缘（注册）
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
