<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { RefreshCw } from 'lucide-vue-next'
import { authApi } from '../services/authApi'

const emit = defineEmits<{
  captchaRefresh: [captchaId: string]
}>()

const captchaImage = ref<string | null>(null)
const captchaId = ref<string>('')
const loading = ref<boolean>(false)

const refreshCaptcha = async () => {
  if (loading.value) return
  loading.value = true
  try {
    const response = await authApi.getCaptcha()
    if (response.ok && response.data) {
      captchaId.value = response.data.captcha_id
      captchaImage.value = response.data.image || null
      emit('captchaRefresh', response.data.captcha_id)
      
      if (!response.data.image && response.data.code) {
        console.warn('Dev Mode Captcha:', response.data.code)
      }
    }
  } catch (e) {
    console.error('Failed to load captcha', e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  refreshCaptcha()
})

defineExpose({
  refresh: refreshCaptcha,
  captchaId
})
</script>

<template>
  <div class="flex items-center gap-2">
    <div 
      class="w-[120px] h-[44px] rounded-xl border border-gray-200 cursor-pointer shadow-sm ink-edge overflow-hidden bg-[#f0f0f0] flex items-center justify-center relative"
      @click="refreshCaptcha"
      title="看不清？点击刷新"
    >
      <img v-if="captchaImage" :src="captchaImage" class="w-full h-full object-cover" alt="验证码" />
      <span v-else-if="loading" class="text-xs text-gray-500">加载中...</span>
      <span v-else class="text-xs text-gray-500">点击获取</span>
    </div>
    <button 
      type="button"
      @click="refreshCaptcha" 
      class="p-2 text-gray-400 hover:text-rouge transition-colors"
      :class="{ 'opacity-50 cursor-not-allowed': loading }"
    >
      <RefreshCw :size="18" :class="{ 'animate-spin': loading }" />
    </button>
  </div>
</template>
