<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
        @click.self="handleCancel"
      >
        <div
          class="relative w-full max-w-md song-card overflow-hidden"
          @click.stop
        >
          <!-- 顶部装饰 -->
          <div class="h-1 bg-gradient-to-r from-rouge via-gamboge to-bamboo"></div>
          
          <!-- 内容区 -->
          <div class="p-6">
            <!-- 图标 -->
            <div class="flex justify-center mb-4">
              <div class="w-16 h-16 rounded-full bg-gamboge/15 border border-gamboge/30 flex items-center justify-center">
                <svg class="w-8 h-8 text-gamboge" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>

            <!-- 标题 -->
            <h3 class="text-xl font-serif text-center text-ink mb-2">
              {{ title || '确认消费' }}
            </h3>

            <!-- 功能名称 -->
            <p class="text-center text-ink/70 mb-4">
              {{ featureName }}
            </p>

            <!-- 价格信息 -->
            <div class="bg-paper border border-ink/10 rounded-xl p-4 mb-4">
              <div class="flex items-center justify-between mb-2">
                <span class="text-sm text-ink/60">消费墨币</span>
                <div class="flex items-center gap-1">
                  <span v-if="hasDiscount" class="text-sm text-ink/40 line-through">
                    {{ originalPrice }}
                  </span>
                  <span class="text-2xl font-bold text-gamboge">
                    {{ price }}
                  </span>
                  <span class="text-sm text-ink/60">墨币</span>
                </div>
              </div>

              <!-- 会员折扣提示 -->
              <div v-if="hasDiscount" class="flex items-center gap-1 text-xs text-rouge mb-2">
                <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span>会员专享 {{ discountRate }}% 折扣</span>
              </div>

              <div class="flex items-center justify-between text-sm">
                <span class="text-ink/60">当前余额</span>
                <span :class="canAfford ? 'text-bamboo font-medium' : 'text-rouge'">
                  {{ currentBalance }} 墨币
                </span>
              </div>

              <!-- 余额不足提示 -->
              <div v-if="!canAfford" class="mt-3 p-3 bg-rouge/10 border border-rouge/20 rounded-lg">
                <p class="text-sm text-rouge flex items-center gap-2">
                  <svg class="w-4 h-4 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                  </svg>
                  <span>墨币不足，还需 {{ shortage }} 墨币</span>
                </p>
              </div>
            </div>

            <!-- 功能描述 -->
            <p v-if="description" class="text-sm text-ink/60 text-center mb-6">
              {{ description }}
            </p>

            <!-- 按钮组 -->
            <div class="flex gap-3">
              <button
                @click="handleCancel"
                class="flex-1 px-4 py-3 rounded-xl border-2 border-ink/10 text-ink/70 hover:bg-ink/5 transition-colors"
                :disabled="loading"
              >
                取消
              </button>
              
              <button
                v-if="canAfford"
                @click="handleConfirm"
                class="flex-1 px-4 py-3 rounded-xl bg-ink text-white font-medium hover:bg-ink/90 hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                :disabled="loading"
              >
                <span v-if="!loading">确认消费</span>
                <span v-else class="flex items-center justify-center gap-2">
                  <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  <span>处理中...</span>
                </span>
              </button>

              <button
                v-else
                @click="handleRecharge"
                class="flex-1 px-4 py-3 rounded-xl bg-rouge hover:bg-rouge/90 text-white font-medium hover:shadow-lg transition-all"
              >
                去充值
              </button>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'

interface Props {
  isOpen: boolean
  featureKey: string
  featureName: string
  price: number
  originalPrice?: number
  currentBalance: number
  description?: string
  title?: string
}

const props = defineProps<Props>()

const emit = defineEmits<{
  confirm: []
  cancel: []
  recharge: []
}>()

const loading = ref(false)

const hasDiscount = computed(() => {
  return props.originalPrice && props.originalPrice > props.price
})

const discountRate = computed(() => {
  if (!hasDiscount.value || !props.originalPrice) return 0
  return Math.round((1 - props.price / props.originalPrice) * 100)
})

const canAfford = computed(() => {
  return props.currentBalance >= props.price
})

const shortage = computed(() => {
  return Math.max(0, props.price - props.currentBalance)
})

const handleConfirm = async () => {
  if (!canAfford.value || loading.value) return
  
  loading.value = true
  try {
    emit('confirm')
  } finally {
    // 让父组件控制 loading 状态
    setTimeout(() => {
      loading.value = false
    }, 500)
  }
}

const handleCancel = () => {
  if (loading.value) return
  emit('cancel')
}

const handleRecharge = () => {
  emit('recharge')
}
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.fade-enter-active .relative,
.fade-leave-active .relative {
  transition: transform 0.3s ease;
}

.fade-enter-from .relative {
  transform: scale(0.95);
}

.fade-leave-to .relative {
  transform: scale(0.95);
}
</style>
