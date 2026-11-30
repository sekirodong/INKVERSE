<template>
  <div class="daily-reading-view">
    <!-- 墨币确认对话框 -->
    <InkCoinConfirmDialog
      v-if="showInkCoinDialog && inkCoinPriceInfo"
      :is-open="showInkCoinDialog"
      :feature-key="'tarot_daily'"
      :feature-name="inkCoinPriceInfo.feature_name"
      :price="inkCoinPriceInfo.price"
      :original-price="inkCoinPriceInfo.original_price"
      :current-balance="inkCoinPriceInfo.current_balance"
      :description="'每日塔罗指引，获得今日运势'"
      @confirm="handleInkCoinConfirm"
      @cancel="handleInkCoinCancel"
      @recharge="() => router.push('/recharge')"
    />

    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
      </svg>
    </button>

    <!-- 标题 -->
    <div class="daily-header">
      <h1 class="daily-title">🌅 每日指引</h1>
      <p class="daily-date">{{ formattedDate }}</p>
    </div>

    <!-- 仪式动画阶段 -->
    <div v-if="ritualPhase !== 'complete'" class="ritual-section">
      <RitualAnimation 
        :phase="ritualPhase" 
        @phase-complete="onRitualPhaseComplete"
      />
      <p class="ritual-hint">{{ ritualHint }}</p>
    </div>

    <!-- 加载状态（后备） -->
    <div v-else-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>正在获取指引...</p>
    </div>

    <!-- 结果展示 -->
    <div v-else-if="reading" class="reading-result">
      <!-- 卡牌展示 -->
      <div class="card-showcase" :class="{ reversed: reading.isReversed }">
        <div class="card-frame">
          <img 
            v-if="reading.card.image" 
            :src="reading.card.image" 
            :alt="reading.card.name"
            class="card-image"
          />
          <div v-else class="card-placeholder">🔮</div>
        </div>
        <div class="card-name">
          {{ reading.card.name }}
          <span v-if="reading.isReversed" class="reversed-badge">逆位</span>
        </div>
      </div>

      <!-- 关键词 -->
      <div class="keyword-section">
        <span class="keyword-label">今日关键词</span>
        <span class="keyword-value">{{ reading.keyword }}</span>
      </div>

      <!-- 寄语 -->
      <div class="message-section">
        <p class="daily-message">{{ reading.message }}</p>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <button class="share-btn" @click="shareReading">
          ✨ 分享今日运势
        </button>
      </div>
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button @click="loadReading">重试</button>
    </div>

    <!-- 分享弹窗 -->
    <div v-if="showShareModal" class="share-modal-overlay" @click.self="showShareModal = false">
      <div class="share-modal">
        <button class="close-modal" @click="showShareModal = false">×</button>
        <ShareCard 
          v-if="reading"
          :card-name="reading.card.name"
          :card-image="reading.card.image"
          :is-reversed="reading.isReversed"
          :keyword="reading.keyword"
          :message="reading.message"
          :show-actions="true"
          @save="onShareSave"
          @share="onShareComplete"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  getDailyReading, 
  restoreCacheFromStorage,
  type DailyReading 
} from '@/services/dailyTarotService'
import RitualAnimation from './tarot/RitualAnimation.vue'
import ShareCard from './tarot/ShareCard.vue'
import { useInkCoin } from '@/composables/useInkCoin'
import InkCoinConfirmDialog from '@/components/InkCoinConfirmDialog.vue'

const router = useRouter()

const emit = defineEmits<{
  (e: 'back'): void
}>()

// 返回上一页
function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    emit('back')
  }
}

// 墨币系统
const { checkPrice, consumeCoins } = useInkCoin()
const showInkCoinDialog = ref(false)
const inkCoinPriceInfo = ref<any>(null)

// 状态
const reading = ref<DailyReading | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)
const showShareModal = ref(false)

// 仪式阶段管理
const ritualPhase = ref<'idle' | 'channeling' | 'shuffling' | 'revealing' | 'complete'>('channeling')
const ritualHint = computed(() => {
  switch (ritualPhase.value) {
    case 'channeling': return '墨墨正在连接星辰能量...'
    case 'shuffling': return '塔罗牌正在洗牌中...'
    case 'revealing': return '命运之门即将开启...'
    default: return ''
  }
})

// 格式化日期
const formattedDate = computed(() => {
  const today = new Date()
  return today.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
  })
})

// 获取用户ID（实际项目中应从认证系统获取）
function getUserId(): string {
  let userId = localStorage.getItem('aetheria_user_id')
  if (!userId) {
    userId = 'user_' + Date.now().toString(36) + Math.random().toString(36).slice(2)
    localStorage.setItem('aetheria_user_id', userId)
  }
  return userId
}

// 加载每日指引
async function loadReading() {
  // 检查墨币价格
  const priceInfo = await checkPrice('tarot_daily')
  
  if (!priceInfo) {
    error.value = '无法获取功能价格，请稍后重试'
    return
  }
  
  // 如果是免费功能，直接开始
  if (priceInfo.is_free) {
    startDailyReading()
    return
  }
  
  // 显示墨币确认对话框
  inkCoinPriceInfo.value = priceInfo
  showInkCoinDialog.value = true
}

// 确认消费墨币后开始占卜
async function handleInkCoinConfirm() {
  if (!inkCoinPriceInfo.value) return
  
  // 消费墨币
  const result = await consumeCoins('tarot_daily', {
    detail: '每日塔罗占卜'
  })
  
  if (!result) {
    error.value = '消费失败，请稍后重试'
    showInkCoinDialog.value = false
    return
  }
  
  if (!result.success) {
    error.value = result.message
    showInkCoinDialog.value = false
    return
  }
  
  // 消费成功，关闭对话框，开始占卜
  showInkCoinDialog.value = false
  startDailyReading()
}

// 取消消费
function handleInkCoinCancel() {
  showInkCoinDialog.value = false
  inkCoinPriceInfo.value = null
}

// 实际的每日塔罗占卜逻辑
async function startDailyReading() {
  loading.value = true
  error.value = null
  
  try {
    const userId = getUserId()
    restoreCacheFromStorage(userId)
    reading.value = await getDailyReading(userId)
  } catch (err) {
    error.value = err instanceof Error ? err.message : '加载失败'
  } finally {
    loading.value = false
  }
}

// 分享
function shareReading() {
  if (!reading.value) return
  showShareModal.value = true
}

// 仪式阶段完成
function onRitualPhaseComplete(phase: string) {
  if (phase === 'channeling') {
    ritualPhase.value = 'shuffling'
    // 2秒后进入下一阶段
    setTimeout(() => {
      ritualPhase.value = 'revealing'
      setTimeout(() => {
        ritualPhase.value = 'complete'
      }, 1500)
    }, 2000)
  }
}

// 分享成功回调
function onShareSave() {
  console.log('卡片已保存')
}

function onShareComplete() {
  showShareModal.value = false
}

onMounted(() => {
  // 启动仪式动画，同时加载数据
  loadReading()
  
  // 自动阶段切换序列
  // 3秒后：channeling -> shuffling
  setTimeout(() => {
    ritualPhase.value = 'shuffling'
    
    // 再过2秒：shuffling -> revealing
    setTimeout(() => {
      ritualPhase.value = 'revealing'
      
      // 再过1.5秒：revealing -> complete
      setTimeout(() => {
        ritualPhase.value = 'complete'
      }, 1500)
    }, 2000)
  }, 3000)
})
</script>

<style scoped>
.daily-reading-view {
  min-height: 100vh;
  background: transparent;
  color: #e2e8f0;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.back-btn {
  position: absolute;
  top: 1.5rem;
  left: 1.5rem;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
}

.back-btn:hover {
  background: rgba(251, 191, 36, 0.2);
  border-color: #fbbf24;
}

.back-btn svg {
  width: 24px;
  height: 24px;
  color: #e2e8f0;
}

.daily-header {
  text-align: center;
  margin-top: 3rem;
  margin-bottom: 2rem;
  background: transparent;
}

.daily-title {
  font-size: 2rem;
  font-weight: 600;
  color: #fbbf24;
  margin: 0;
  text-shadow: 0 0 20px rgba(251, 191, 36, 0.3);
}

.daily-date {
  color: rgba(251, 191, 36, 0.6);
  margin-top: 0.5rem;
  font-size: 0.9rem;
}

.loading-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 3px solid rgba(251, 191, 36, 0.2);
  border-top-color: #fbbf24;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.reading-result {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rem;
  max-width: 400px;
  width: 100%;
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 12px;
  padding: 2rem;
  background: radial-gradient(ellipse at top, #1e293b, #0f172a 90%);
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.1);
}

.card-showcase {
  text-align: center;
}

.card-showcase.reversed .card-image {
  transform: rotate(180deg);
}

.card-frame {
  width: 200px;
  height: 320px;
  background: #fffbeb;
  border: 4px solid #fbbf24;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 0 40px rgba(251, 191, 36, 0.3);
  animation: cardAppear 0.8s ease-out;
}

@keyframes cardAppear {
  from {
    opacity: 0;
    transform: translateY(50px) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.card-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 4rem;
  background: linear-gradient(135deg, #1e1b4b, #4c1d95);
}

.card-name {
  margin-top: 1rem;
  font-size: 1.25rem;
  font-weight: 600;
  color: #fef3c7;
}

.reversed-badge {
  background: rgba(239, 68, 68, 0.8);
  color: white;
  font-size: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  margin-left: 0.5rem;
}

.keyword-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
}

.keyword-label {
  font-size: 0.8rem;
  color: rgba(251, 191, 36, 0.6);
  text-transform: uppercase;
  letter-spacing: 0.2em;
}

.keyword-value {
  font-size: 2rem;
  font-weight: 700;
  color: #fbbf24;
  text-shadow: 0 0 20px rgba(251, 191, 36, 0.5);
}

.message-section {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 12px;
  padding: 1.5rem;
  text-align: center;
}

.daily-message {
  color: #e2e8f0;
  line-height: 1.8;
  font-size: 1rem;
  margin: 0;
}

.action-buttons {
  margin-top: 1rem;
}

.share-btn {
  background: linear-gradient(135deg, #7c3aed, #4c1d95);
  border: none;
  color: white;
  padding: 1rem 2rem;
  font-size: 1rem;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s;
}

.share-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(124, 58, 237, 0.4);
}

.error-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.error-state button {
  background: #fbbf24;
  color: #0f172a;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  cursor: pointer;
}

/* 仪式区域 - 外围大盒子，渐变背景 + 金色边框 */
.ritual-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  width: 100% !important;
  max-width: 800px !important;
  min-width: 600px;
  background: radial-gradient(ellipse at top, #1e293b, #0f172a 90%);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.1);
}

/* 仪式提示文字 */
.ritual-hint {
  color: rgba(251, 191, 36, 0.8);
  font-size: 0.9rem;
  text-align: center;
  animation: fadeInOut 2s ease-in-out infinite;
}

@keyframes fadeInOut {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

/* 分享弹窗 */
.share-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.share-modal {
  position: relative;
  max-height: 90vh;
  overflow-y: auto;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { transform: translateY(30px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.close-modal {
  position: absolute;
  top: 10px;
  right: 10px;
  width: 36px;
  height: 36px;
  background: rgba(0, 0, 0, 0.5);
  border: none;
  border-radius: 50%;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.close-modal:hover {
  background: rgba(0, 0, 0, 0.8);
  transform: scale(1.1);
}
</style>
