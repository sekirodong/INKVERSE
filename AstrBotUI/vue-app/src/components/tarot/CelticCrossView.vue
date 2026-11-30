<template>
  <div class="celtic-cross-view">
    <!-- 墨币确认对话框 -->
    <InkCoinConfirmDialog
      v-if="showInkCoinDialog && inkCoinPriceInfo"
      :is-open="showInkCoinDialog"
      :feature-key="'tarot_celtic'"
      :feature-name="inkCoinPriceInfo.feature_name"
      :price="inkCoinPriceInfo.price"
      :original-price="inkCoinPriceInfo.original_price"
      :current-balance="inkCoinPriceInfo.current_balance"
      :description="'凯尔特十字牌阵，全方位解读当前状况'"
      @confirm="handleInkCoinConfirm"
      @cancel="handleInkCoinCancel"
      @recharge="() => router.push('/recharge')"
    />

    <!-- 返回按钮 -->
    <button class="back-btn" @click="handleBack">
      <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
      </svg>
    </button>

    <!-- 阶段：输入问题 -->
    <div v-if="phase === 'input'" class="input-phase">
      <div class="inquiry-header">
        <h1 class="inquiry-title">凯尔特十字牌阵</h1>
        <p class="inquiry-subtitle">最全面的塔罗牌阵，揭示生命的深层脉络</p>
      </div>

      <div class="input-form">
        <!-- 领域选择 -->
        <div class="field-group">
          <label class="field-label">关注领域</label>
          <div class="domain-grid">
            <button
              v-for="domain in DOMAINS"
              :key="domain.id"
              class="domain-btn"
              :class="{ active: selectedDomain === domain.id }"
              @click="selectedDomain = domain.id"
            >
              <span class="domain-icon">{{ domain.icon }}</span>
              <span class="domain-label">{{ domain.label }}</span>
            </button>
          </div>
        </div>

        <!-- 问题输入 -->
        <div class="field-group">
          <label class="field-label">你的问题</label>
          <textarea
            v-model="question"
            class="question-input"
            placeholder="例如：我的职业发展方向？/ 这段感情的未来？/ 我该如何应对当前的困境？"
            rows="4"
          ></textarea>
        </div>

        <!-- 开始按钮 -->
        <button 
          class="start-btn" 
          :disabled="!canStart"
          @click="startReading"
        >
          开始占卜
        </button>
      </div>
    </div>

    <!-- 阶段：抽牌 - 全屏交互式抽牌 -->
    <div v-else-if="phase === 'drawing'" class="drawing-phase-fullscreen">
      <TarotFan3D 
        :enabled="phase === 'drawing'" 
        :max-cards="10"
        @cards-selected="onFanCardsSelected"
      />
      <div class="drawing-overlay">
        <p class="draw-instruction">✦ 请选择 10 张塔罗牌 ✦</p>
        <p class="draw-progress">已选择: {{ userSelectedCards.length }} / 10</p>
      </div>
    </div>

    <!-- 加载阶段 -->
    <div v-if="phase === 'loading'" class="loading-phase">
      <div class="loading-content">
        <div class="spread-animation">
          <div v-for="i in 10" :key="i" class="loading-card" :style="{ animationDelay: `${i * 0.15}s` }"></div>
        </div>
        <p class="loading-text">{{ loadingMessage }}</p>
      </div>
    </div>

    <!-- 结果阶段 -->
    <div v-if="phase === 'result' && reading" class="result-phase">
      <!-- 牌阵标题 -->
      <div class="spread-header">
        <h2 class="spread-name">凯尔特十字牌阵</h2>
        <p class="spread-question">「{{ reading.question }}」</p>
      </div>

      <!-- 牌阵布局 -->
      <div class="spread-layout spread-celtic_cross">
        <div
          v-for="(item, index) in reading.cards"
          :key="index"
          class="spread-card"
          :class="{ reversed: item.card.isReversed }"
          :style="{ animationDelay: `${index * 0.3}s` }"
        >
          <div class="card-position-label">{{ item.position }}</div>
          <div class="card-frame">
            <img 
              v-if="item.card.image" 
              :src="item.card.image" 
              :alt="item.card.name"
              class="card-img"
            />
            <div v-else class="card-placeholder">🔮</div>
          </div>
          <div class="card-name">
            {{ item.card.name }}
            <span v-if="item.card.isReversed" class="reversed-tag">逆位</span>
          </div>
        </div>
      </div>

      <!-- 分段解析 -->
      <div class="interpretation-section">
        <h3 class="section-title">✦ 分段解析</h3>
        <div class="interpretation-cards">
          <div 
            v-for="(item, index) in reading.cards" 
            :key="index"
            class="interpretation-card"
          >
            <div class="interp-header">
              <div class="interp-header-left">
                <span class="interp-pos-num">{{ index + 1 }}</span>
                <div class="interp-header-info">
                  <span class="interp-position">{{ item.position }}</span>
                  <span class="interp-card-name">{{ item.card.name }}
                    <span v-if="item.card.isReversed" class="interp-reversed-badge">⤴ 逆位</span>
                  </span>
                </div>
              </div>
              <div class="interp-pos-desc">{{ positionDescriptions[index] }}</div>
            </div>
            <!-- 4维度展示 -->
            <div v-if="parseDimensions(item.interpretation).length > 0" class="interp-dimensions">
              <div 
                v-for="(dim, di) in parseDimensions(item.interpretation)" 
                :key="di"
                class="interp-dim"
              >
                <div class="interp-dim-label">
                  <span class="interp-dim-icon">{{ dim.icon }}</span>
                  {{ dim.label }}
                </div>
                <div class="interp-dim-content">{{ dim.content }}</div>
              </div>
            </div>
            <!-- fallback 纯文本 -->
            <p v-else class="interp-text">{{ item.interpretation }}</p>
          </div>
        </div>
      </div>

      <!-- 综合结论 -->
      <div class="conclusion-section">
        <h3 class="section-title">✦ 综合结论</h3>
        <div class="conclusion-text" v-html="formattedConclusion"></div>
        <div class="verdict" :class="reading.verdict">
          {{ reading.verdict === 'yes' ? '🌟 YES' : reading.verdict === 'no' ? '🌑 NO' : '🌓 MAYBE' }}
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <button class="retry-btn" @click="reset">重新提问</button>
      </div>
    </div>

    <!-- 右下角吉祥物 + 对话面板（仅在结果阶段显示）-->
    <template v-if="phase === 'result' && reading">
      <!-- 浮动对话面板 -->
      <Transition name="chat-panel">
        <div v-if="showChatPanel" class="inquiry-chat-panel">
          <div class="chat-panel-header">
            <div class="chat-panel-title">
              <span class="chat-panel-icon">🔮</span>
              <span>塔罗深度解读</span>
            </div>
            <button class="chat-panel-close" @click="showChatPanel = false">✕</button>
          </div>
          <div ref="inquiryChatAreaRef" class="chat-panel-messages">
            <div
              v-for="(msg, index) in inquiryChatMessages"
              :key="index"
              class="chat-msg"
              :class="msg.role === 'user' ? 'chat-msg-user' : 'chat-msg-ai'"
            >
              {{ msg.content }}
            </div>
            <div v-if="isInquiryTyping" class="typing-dots">
              <span></span><span></span><span></span>
            </div>
          </div>
          <div class="chat-panel-input">
            <input
              v-model="inquiryChatInput"
              type="text"
              placeholder="针对这次占卜结果追问..."
              :disabled="isInquiryTyping"
              @keypress.enter="sendInquiryChat"
            />
            <button class="chat-send-btn" @click="sendInquiryChat" :disabled="isInquiryTyping || !inquiryChatInput.trim()">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"></path></svg>
            </button>
          </div>
        </div>
      </Transition>

      <!-- 吉祥物形象 -->
      <Transition name="bubble-fade">
      <div
        v-if="!showChatPanel"
        class="inquiry-mascot"
        :class="{ 'mascot-hovered': isMascotHovered }"
        @click="toggleChatPanel"
        @mouseenter="isMascotHovered = true"
        @mouseleave="isMascotHovered = false"
      >
        <div class="mascot-breathe">
          <div class="mascot-golden-ring"></div>
          <img src="/tarot/tarot.png" alt="塔罗占卜师" class="mascot-image" />
        </div>
        <div class="mascot-shadow"></div>
        <Transition name="bubble-fade">
          <div v-if="!showChatPanel" class="mascot-hint">
            点我深度解读~
          </div>
        </Transition>
      </div>
      </Transition>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import {
  DOMAINS,
  continueConversation,
  type TarotCard,
  type ChatMessage
} from '@/services/aetheriaTarotService'
import {
  generateStructuredReading,
  type InquiryReading
} from '@/services/inquiryTarotService'
import TarotFan3D from '@/components/TarotFan3D.vue'
import { useInkCoin } from '@/composables/useInkCoin'
import InkCoinConfirmDialog from '@/components/InkCoinConfirmDialog.vue'
import api from '@/services/api'

const router = useRouter()

const emit = defineEmits<{
  (e: 'back'): void
}>()

// 墨币系统
const { checkPrice, consumeCoins } = useInkCoin()
const showInkCoinDialog = ref(false)
const inkCoinPriceInfo = ref<any>(null)

// 位置描述
const positionDescriptions = [
  '代表你当前所处的状况与核心能量',
  '横跨现状之上，揭示你面临的主要障碍或挑战',
  '你意识层面关注的目标或期望',
  '你潜意识中隐藏的真实动机与深层感受',
  '影响你走到今天的过去事件或经历',
  '即将到来的近期发展趋势',
  '你对自己的认知和内在态度',
  '外部环境与周围人对你的影响',
  '你内心最深处的希望或潜藏的恐惧',
  '综合所有能量后，事态最终的走向与结果'
]

// 状态
const phase = ref<'input' | 'drawing' | 'loading' | 'result'>('input')
const selectedDomain = ref('')
const question = ref('')
const reading = ref<InquiryReading | null>(null)
const loadingMessage = ref('正在解读牌面...')
const userSelectedCards = ref<TarotCard[]>([])

// 计算属性
const canStart = computed(() => selectedDomain.value && question.value.trim().length > 5)

// 解析四维度内容
interface Dimension {
  icon: string
  label: string
  content: string
}

function parseDimensions(text: string): Dimension[] {
  if (!text) return []
  
  const iconMap: Record<string, { icon: string; label: string }> = {
    '牌面象征': { icon: '🎴', label: '牌面象征' },
    '位置含义': { icon: '📍', label: '位置含义' },
    '具体指引': { icon: '🔮', label: '具体指引' },
    '能量提示': { icon: '⚡', label: '能量提示' }
  }
  
  // 匹配 emoji + 维度名 或 纯维度名，后面跟冒号
  const regex = /(?:🎴|📍|🔮|⚡)?\s*(牌面象征|位置含义|具体指引|能量提示)[：:](.*?)(?=(?:🎴|📍|🔮|⚡)?\s*(?:牌面象征|位置含义|具体指引|能量提示)[：:]|$)/gs
  const matches = [...text.matchAll(regex)]
  
  if (matches.length >= 2) {
    return matches.map(m => {
      const label = m[1].trim()
      const content = m[2].trim().replace(/^[•\-]\s*/, '')
      const info = iconMap[label] || { icon: '✦', label }
      return { icon: info.icon, label: info.label, content }
    })
  }
  
  return []
}

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

// 格式化结论文本：先 HTML 转义，再做受控的段落/换行渲染，避免 AI 输出注入
const formattedConclusion = computed(() => {
  if (!reading.value?.conclusion) return ''
  return reading.value.conclusion
    .split(/\n\n+/)
    .filter(p => p.trim())
    .map(p => {
      const safe = escapeHtml(p).replace(/\n/g, '<br>')
      if (p.trim().startsWith('•')) {
        return `<p class="conclusion-list">${safe}</p>`
      }
      return `<p>${safe}</p>`
    })
    .join('')
})

// 开始占卜
async function startReading() {
  if (!canStart.value) return
  
  // 检查墨币价格
  const priceInfo = await checkPrice('tarot_celtic')
  
  if (!priceInfo) {
    alert('无法获取功能价格，请稍后重试')
    return
  }
  
  // 如果是免费功能，直接开始
  if (priceInfo.is_free) {
    beginCelticCrossReading()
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
  const result = await consumeCoins('tarot_celtic', {
    detail: `凯尔特十字占卜 - ${question.value.substring(0, 20)}`
  })
  
  if (!result) {
    alert('消费失败，请稍后重试')
    showInkCoinDialog.value = false
    return
  }
  
  if (!result.success) {
    alert(result.message)
    showInkCoinDialog.value = false
    return
  }
  
  // 消费成功，关闭对话框，开始占卜
  showInkCoinDialog.value = false
  beginCelticCrossReading()
}

// 取消消费
function handleInkCoinCancel() {
  showInkCoinDialog.value = false
  inkCoinPriceInfo.value = null
}

// 实际的凯尔特十字占卜逻辑
function beginCelticCrossReading() {
  phase.value = 'drawing'
  userSelectedCards.value = []
}

// 用户抽牌完成回调
async function onFanCardsSelected(cards: TarotCard[]) {
  userSelectedCards.value = cards
  phase.value = 'loading'
  loadingMessage.value = '正在分析问题意图...'

  try {
    await new Promise(r => setTimeout(r, 1000))
    loadingMessage.value = '正在展开凯尔特十字牌阵...'

    await new Promise(r => setTimeout(r, 800))
    loadingMessage.value = '正在深度解读牌面...'

    // 直接使用 celtic_cross 牌阵
    reading.value = await generateStructuredReading(
      question.value,
      selectedDomain.value,
      'celtic_cross',
      cards.slice(0, 10)
    )

    // 🔥 自动保存凯尔特十字占卜历史记录（fire-and-forget，不阻塞 UI）
    if (reading.value) {
      try {
        api.tarotHistory.save({
          mode: 'celtic_cross',
          question: question.value,
          spread_type: 'celtic_cross',
          cards: reading.value.cards.map(c => ({
            name: c.card.name,
            isReversed: c.card.isReversed,
            position: c.position,
            interpretation: c.interpretation
          })),
          interpretation: reading.value.conclusion,
          verdict: reading.value.verdict,
        }).catch(e => console.warn('保存凯尔特十字历史失败:', e))
      } catch { /* ignore */ }
    }

    await new Promise(r => setTimeout(r, 500))
    phase.value = 'result'
  } catch (err) {
    console.error('占卜失败:', err)
    phase.value = 'input'
  }
}

// 重置
function reset() {
  phase.value = 'input'
  reading.value = null
  question.value = ''
  selectedDomain.value = ''
  userSelectedCards.value = []
  showChatPanel.value = false
  inquiryChatMessages.value = []
  inquiryChatInput.value = ''
  isInquiryTyping.value = false
  hasSentWelcome.value = false
}

// 返回
function handleBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    emit('back')
  }
}

// ========== 吉祥物 + 深度对话面板 ==========
const showChatPanel = ref(false)
const isMascotHovered = ref(false)
const inquiryChatMessages = ref<ChatMessage[]>([])
const inquiryChatInput = ref('')
const isInquiryTyping = ref(false)
const inquiryChatAreaRef = ref<HTMLElement | null>(null)
const hasSentWelcome = ref(false)


function scrollChatToBottom() {
  nextTick(() => {
    if (inquiryChatAreaRef.value) {
      inquiryChatAreaRef.value.scrollTop = inquiryChatAreaRef.value.scrollHeight
    }
  })
}

function buildInquiryContext(): string {
  if (!reading.value) return ''
  const r = reading.value
  const cardsInfo = r.cards
    .map(item => `${item.position}：${item.card.name}${item.card.isReversed ? '（逆位）' : ''} — ${item.interpretation}`)
    .join('\n')
  return `用户的占卜问题：「${r.question}」
领域：${r.domain}
牌阵类型：凯尔特十字牌阵

抽到的牌：
${cardsInfo}

综合结论：${r.conclusion}
判定：${r.verdict === 'yes' ? 'YES' : r.verdict === 'no' ? 'NO' : 'MAYBE'}`
}

async function toggleChatPanel() {
  showChatPanel.value = !showChatPanel.value
  if (showChatPanel.value && !hasSentWelcome.value) {
    hasSentWelcome.value = true
    isInquiryTyping.value = true
    scrollChatToBottom()
    try {
      const context = buildInquiryContext()
      const cards = reading.value?.cards.map(item => item.card) || []
      const welcomePrompt = `${context}\n\n请作为塔罗占卜师墨墨，用一段简短的开场白（50字以内）告诉用户你已经看到了这次凯尔特十字牌阵的结果，邀请他们针对结果进行追问。语气神秘但温暖。`
      const messages: ChatMessage[] = [{ role: 'user', content: welcomePrompt }]
      const response = await continueConversation(messages, welcomePrompt, cards)
      inquiryChatMessages.value.push({ role: 'assistant', content: response })
    } catch {
      inquiryChatMessages.value.push({ role: 'assistant', content: '✨ 我已感知到这次占卜的能量波动...有什么想深入探讨的吗？' })
    }
    isInquiryTyping.value = false
    scrollChatToBottom()
  }
}

async function sendInquiryChat() {
  const text = inquiryChatInput.value.trim()
  if (!text || isInquiryTyping.value) return
  inquiryChatMessages.value.push({ role: 'user', content: text })
  inquiryChatInput.value = ''
  scrollChatToBottom()
  isInquiryTyping.value = true
  scrollChatToBottom()
  try {
    const context = buildInquiryContext()
    const cards = reading.value?.cards.map(item => item.card) || []
    const contextualMessage = `[占卜上下文]\n${context}\n\n[用户追问] ${text}`
    const response = await continueConversation(inquiryChatMessages.value, contextualMessage, cards)
    inquiryChatMessages.value.push({ role: 'assistant', content: response })
  } catch {
    inquiryChatMessages.value.push({ role: 'assistant', content: '星辰的低语暂时模糊了...请再试一次。' })
  }
  isInquiryTyping.value = false
  scrollChatToBottom()
}
</script>

<style scoped>
.celtic-cross-view {
  min-height: 100vh;
  background: transparent;
  color: #e2e8f0;
  padding: 2rem 1rem;
  overflow-y: auto;
}

.back-btn {
  position: fixed;
  top: 1.5rem;
  left: 1.5rem;
  z-index: 100;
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

/* 输入阶段 */
.input-phase {
  max-width: 1200px !important;
  width: calc(100% - 2rem) !important;
  margin: 0 auto;
  background: radial-gradient(ellipse at top, #1e293b, #0f172a 90%);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 12px;
  padding: 4rem 3rem 2rem 3rem;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.1);
}

.inquiry-header {
  text-align: center;
  margin-bottom: 2rem;
}

.inquiry-title {
  font-size: 2rem;
  color: #fbbf24;
  margin: 0;
}

.inquiry-subtitle {
  color: rgba(251, 191, 36, 0.6);
  margin-top: 0.5rem;
}

.input-form {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.field-label {
  font-size: 0.9rem;
  color: rgba(251, 191, 36, 0.8);
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.domain-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.domain-btn {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(100, 116, 139, 0.3);
  border-radius: 12px;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  transition: all 0.3s;
  color: #e2e8f0;
}

.domain-btn.active {
  border-color: #fbbf24;
  background: rgba(251, 191, 36, 0.1);
}

.domain-icon {
  font-size: 1.5rem;
}

.domain-label {
  font-size: 0.9rem;
}

.question-input {
  background: rgba(15, 23, 42, 0.6);
  border: 1px solid rgba(100, 116, 139, 0.3);
  border-radius: 12px;
  padding: 1rem;
  color: #e2e8f0;
  font-size: 1rem;
  resize: none;
  font-family: inherit;
}

.question-input:focus {
  outline: none;
  border-color: #fbbf24;
}

.start-btn {
  background: linear-gradient(135deg, #7c3aed, #4c1d95);
  border: none;
  color: white;
  padding: 1rem 2rem;
  font-size: 1.1rem;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s;
}

.start-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.start-btn:not(:disabled):hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(124, 58, 237, 0.4);
}

/* 加载阶段 */
.loading-phase {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 抽牌阶段 */
.drawing-phase-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  z-index: 100;
  background: #0f172a;
}

.drawing-overlay {
  position: fixed;
  top: 100px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 2001;
  pointer-events: none;
  text-align: center;
}

.draw-instruction {
  color: rgba(251, 191, 36, 0.9);
  font-size: 1.5rem;
  letter-spacing: 0.2em;
  text-shadow: 0 0 20px rgba(251, 191, 36, 0.5);
  animation: pulse 2s ease-in-out infinite;
  margin: 0 0 0.5rem 0;
}

.draw-progress {
  color: rgba(251, 191, 36, 0.7);
  font-size: 1rem;
  letter-spacing: 0.1em;
  margin: 0;
}

@keyframes pulse {
  0%, 100% { opacity: 0.8; }
  50% { opacity: 1; }
}

.loading-content {
  text-align: center;
}

.spread-animation {
  display: flex;
  gap: 0.5rem;
  justify-content: center;
  margin-bottom: 2rem;
  flex-wrap: wrap;
}

.loading-card {
  width: 50px;
  height: 75px;
  background: linear-gradient(135deg, #4c1d95, #1e1b4b);
  border: 2px solid #7c3aed;
  border-radius: 6px;
  animation: cardFloat 1.5s ease-in-out infinite;
}

@keyframes cardFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-20px); }
}

.loading-text {
  color: rgba(251, 191, 36, 0.8);
  font-size: 1.1rem;
}

/* 结果阶段 */
.result-phase {
  max-width: 900px;
  margin: 0 auto;
  background: radial-gradient(ellipse at top, #1e293b, #0f172a 90%);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.1);
}

.spread-header {
  text-align: center;
  margin-bottom: 2rem;
}

.spread-name {
  font-size: 1.5rem;
  color: #fbbf24;
  margin: 0;
}

.spread-question {
  color: rgba(251, 191, 36, 0.6);
  font-style: italic;
  margin-top: 0.5rem;
}

/* 牌阵布局 */
.spread-layout {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  flex-wrap: wrap;
  margin-bottom: 3rem;
}

.spread-card {
  text-align: center;
  animation: cardReveal 0.6s ease-out forwards;
  opacity: 0;
}

@keyframes cardReveal {
  from {
    opacity: 0;
    transform: translateY(30px) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.card-position-label {
  font-size: 0.8rem;
  color: rgba(251, 191, 36, 0.7);
  margin-bottom: 0.5rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.spread-card .card-frame {
  width: 120px;
  height: 180px;
  background: #fffbeb;
  border: 3px solid #fbbf24;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.2);
}

.spread-card.reversed .card-img {
  transform: rotate(180deg);
}

.card-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
  background: linear-gradient(135deg, #1e1b4b, #4c1d95);
}

.card-name {
  margin-top: 0.5rem;
  font-size: 0.85rem;
  color: #fef3c7;
}

.reversed-tag {
  background: rgba(239, 68, 68, 0.8);
  color: white;
  font-size: 0.65rem;
  padding: 0.15rem 0.4rem;
  border-radius: 3px;
  margin-left: 0.3rem;
}

/* 解析区域 */
.interpretation-section,
.conclusion-section {
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 16px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.section-title {
  font-size: 1.1rem;
  color: #fbbf24;
  margin: 0 0 1rem 0;
}

.interpretation-cards {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.interpretation-card {
  background: rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(124, 58, 237, 0.15);
  border-radius: 14px;
  padding: 1.25rem;
  transition: border-color 0.3s;
}

.interpretation-card:hover {
  border-color: rgba(251, 191, 36, 0.3);
}

.interp-header {
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid rgba(124, 58, 237, 0.15);
}

.interp-header-left {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  margin-bottom: 0.4rem;
}

.interp-pos-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, #7c3aed, #4c1d95);
  color: white;
  font-size: 0.8rem;
  font-weight: bold;
  flex-shrink: 0;
  margin-top: 2px;
}

.interp-header-info {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.interp-position {
  color: #fbbf24;
  font-size: 1rem;
  font-weight: bold;
}

.interp-card-name {
  color: #fef3c7;
  font-size: 0.9rem;
}

.interp-reversed-badge {
  background: rgba(239, 68, 68, 0.8);
  color: white;
  font-size: 0.65rem;
  padding: 0.1rem 0.35rem;
  border-radius: 4px;
  margin-left: 0.3rem;
}

.interp-pos-desc {
  font-size: 0.78rem;
  color: rgba(167, 139, 250, 0.6);
  line-height: 1.4;
  margin-left: 2.6rem;
}

/* 四维度卡片 */
.interp-dimensions {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.interp-dim {
  background: rgba(30, 27, 75, 0.4);
  border: 1px solid rgba(124, 58, 237, 0.12);
  border-radius: 10px;
  padding: 0.7rem 1rem;
  transition: border-color 0.3s;
}

.interp-dim:hover {
  border-color: rgba(251, 191, 36, 0.25);
}

.interp-dim-label {
  font-size: 0.82rem;
  color: #a78bfa;
  font-weight: bold;
  margin-bottom: 0.3rem;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.interp-dim-icon {
  font-size: 0.95rem;
}

.interp-dim-content {
  font-size: 0.88rem;
  color: #cbd5e1;
  line-height: 1.7;
}

.interp-text {
  color: #cbd5e1;
  line-height: 1.6;
  margin: 0;
  font-size: 0.95rem;
}

.conclusion-text {
  color: #e2e8f0;
  line-height: 1.8;
  margin: 0 0 1.5rem 0;
}

.conclusion-text p {
  margin: 0 0 1rem 0;
}

.conclusion-text p:last-child {
  margin-bottom: 0;
}

.conclusion-text .conclusion-list {
  background: rgba(251, 191, 36, 0.05);
  border-left: 3px solid rgba(251, 191, 36, 0.3);
  padding: 0.75rem 1rem;
  border-radius: 0 8px 8px 0;
}

.verdict {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 700;
  padding: 1rem;
  border-radius: 10px;
}

.verdict.yes {
  background: rgba(34, 197, 94, 0.2);
  color: #4ade80;
}

.verdict.no {
  background: rgba(239, 68, 68, 0.2);
  color: #f87171;
}

.verdict.maybe {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-top: 2rem;
  padding-bottom: 3rem;
}

.retry-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #e2e8f0;
  padding: 0.75rem 2rem;
  font-size: 1rem;
  border-radius: 30px;
  cursor: pointer;
  transition: all 0.3s;
}

.retry-btn:hover {
  background: rgba(251, 191, 36, 0.2);
  border-color: #fbbf24;
}

/* ========== 吉祥物 ========== */
.inquiry-mascot {
  position: fixed;
  bottom: 2rem;
  right: 2rem;
  width: 180px;
  height: 195px;
  cursor: pointer;
  z-index: 1000;
  perspective: 800px;
  user-select: none;
}

.mascot-breathe {
  width: 100%;
  height: 100%;
  animation: mascot-breathe 4s ease-in-out infinite;
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1),
              filter 0.3s ease-out;
}

.mascot-hovered .mascot-breathe {
  animation: none;
  transform: translateY(-10px) scale(1.08);
  filter: drop-shadow(0 16px 20px rgba(251, 191, 36, 0.3));
}

.mascot-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  filter: drop-shadow(0 8px 12px rgba(50, 30, 10, 0.3));
}

.mascot-shadow {
  position: absolute;
  bottom: -4px;
  left: 50%;
  transform: translateX(-50%) rotateX(60deg);
  width: 60px;
  height: 12px;
  background: radial-gradient(rgba(50, 30, 10, 0.3), transparent 70%);
  animation: shadow-breathe 4s ease-in-out infinite;
  z-index: -1;
}

.mascot-hovered .mascot-shadow {
  animation: none;
  opacity: 0.15;
  transform: translateX(-50%) rotateX(60deg) scale(0.8);
}

.mascot-hint {
  position: absolute;
  bottom: 110%;
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
  font-size: 12px;
  color: rgba(251, 191, 36, 0.7);
  font-family: KaiTi, serif;
  pointer-events: none;
}

@keyframes mascot-breathe {
  0%, 100% { transform: translateY(0) scale(1, 1); }
  50% { transform: translateY(-6px) scale(1.02, 0.98); }
}

@keyframes shadow-breathe {
  0%, 100% { transform: translateX(-50%) rotateX(60deg) scale(1); opacity: 0.3; }
  50% { transform: translateX(-50%) rotateX(60deg) scale(0.8); opacity: 0.15; }
}

/* 金色圆圈 */
.mascot-golden-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 140px;
  height: 140px;
  border-radius: 50%;
  border: 2.5px solid transparent;
  border-top-color: #fbbf24;
  border-right-color: rgba(251, 191, 36, 0.6);
  border-bottom-color: rgba(251, 191, 36, 0.2);
  border-left-color: rgba(251, 191, 36, 0.4);
  animation: golden-ring-spin 4s linear infinite;
  pointer-events: none;
  z-index: 10;
  box-shadow: 0 0 15px rgba(251, 191, 36, 0.15), inset 0 0 15px rgba(251, 191, 36, 0.05);
}

@keyframes golden-ring-spin {
  from { transform: translate(-50%, -50%) rotate(0deg); }
  to { transform: translate(-50%, -50%) rotate(360deg); }
}

.bubble-fade-enter-active { transition: all 0.3s ease-out; }
.bubble-fade-leave-active { transition: all 0.3s ease-in; }
.bubble-fade-enter-from, .bubble-fade-leave-to { opacity: 0; transform: translateX(-50%) translateY(5px); }

/* ========== 浮动对话面板 ========== */
.inquiry-chat-panel {
  position: fixed;
  bottom: 130px;
  right: 2rem;
  width: 380px;
  max-height: 500px;
  background: rgba(15, 23, 42, 0.92);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 16px;
  box-shadow: 0 0 40px rgba(251, 191, 36, 0.1), 0 20px 60px rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 999;
}

.chat-panel-header {
  padding: 0.75rem 1rem;
  border-bottom: 1px solid rgba(251, 191, 36, 0.15);
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(15, 23, 42, 0.5);
}

.chat-panel-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #fef3c7;
  font-size: 0.9rem;
  font-weight: 600;
}

.chat-panel-icon { font-size: 1.1rem; }

.chat-panel-close {
  background: none;
  border: none;
  color: rgba(226, 232, 240, 0.6);
  font-size: 1rem;
  cursor: pointer;
  padding: 0.25rem;
  transition: color 0.2s;
}

.chat-panel-close:hover { color: #fbbf24; }

.chat-panel-messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  max-height: 350px;
  min-height: 200px;
}

.chat-msg {
  max-width: 85%;
  padding: 0.6rem 0.9rem;
  border-radius: 12px;
  font-size: 0.88rem;
  line-height: 1.5;
  word-break: break-word;
}

.chat-msg-user {
  align-self: flex-end;
  background: linear-gradient(135deg, #7c3aed, #6366f1);
  color: white;
  border-bottom-right-radius: 4px;
}

.chat-msg-ai {
  align-self: flex-start;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.15);
  color: #e2e8f0;
  border-bottom-left-radius: 4px;
}

.typing-dots {
  display: flex;
  gap: 4px;
  align-self: flex-start;
  padding: 0.6rem 0.9rem;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.15);
  border-radius: 12px;
  border-bottom-left-radius: 4px;
}

.typing-dots span {
  width: 6px;
  height: 6px;
  background: #fbbf24;
  border-radius: 50%;
  animation: dot-bounce 1.4s infinite ease-in-out;
}

.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }

@keyframes dot-bounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}

.chat-panel-input {
  display: flex;
  gap: 0.5rem;
  padding: 0.75rem;
  border-top: 1px solid rgba(251, 191, 36, 0.15);
  background: rgba(15, 23, 42, 0.5);
}

.chat-panel-input input {
  flex: 1;
  background: rgba(2, 6, 23, 0.5);
  border: 1px solid rgba(100, 116, 139, 0.3);
  border-radius: 8px;
  padding: 0.5rem 0.75rem;
  color: #e2e8f0;
  font-size: 0.88rem;
  font-family: inherit;
}

.chat-panel-input input:focus {
  outline: none;
  border-color: #fbbf24;
}

.chat-send-btn {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, #d97706, #f59e0b);
  border: none;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
  flex-shrink: 0;
}

.chat-send-btn:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 0 12px rgba(245, 158, 11, 0.4);
}

.chat-send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.chat-send-btn svg {
  width: 18px;
  height: 18px;
  color: #0f172a;
}

.chat-panel-enter-active { transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.chat-panel-leave-active { transition: all 0.2s ease-in; }
.chat-panel-enter-from { opacity: 0; transform: translateY(20px) scale(0.95); }
.chat-panel-leave-to { opacity: 0; transform: translateY(10px) scale(0.98); }

.chat-panel-messages::-webkit-scrollbar { width: 4px; }
.chat-panel-messages::-webkit-scrollbar-track { background: transparent; }
.chat-panel-messages::-webkit-scrollbar-thumb {
  background: rgba(251, 191, 36, 0.2);
  border-radius: 2px;
}

/* === Direction 1: Celestial Amethyst Sanctuary Unification === */
.inquiry-view,
.celtic-cross-view {
  min-height: calc(100vh - 76px);
  padding: 1.5rem 1rem 3rem;
  color: #f3effa;
  font-family: var(--font-sans-clean, 'PingFang SC', 'Noto Sans SC', sans-serif);
}

.back-btn {
  display: none !important;
}

.input-phase {
  max-width: 720px !important;
  width: 100% !important;
  margin: 0.75rem auto 0;
  background: linear-gradient(180deg, rgba(38, 29, 62, 0.92) 0%, rgba(22, 17, 36, 0.96) 100%);
  border: 1px solid rgba(212, 175, 106, 0.28);
  border-radius: 20px;
  padding: 2.5rem 2.25rem 2.25rem;
  box-shadow:
    0 20px 48px -20px rgba(5, 3, 12, 0.9),
    inset 0 1px 0 rgba(196, 181, 253, 0.12);
}

.inquiry-header {
  text-align: center;
  margin-bottom: 2rem;
  padding-bottom: 1.35rem;
  border-bottom: 1px solid rgba(212, 175, 106, 0.18);
}

.inquiry-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1.65rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: #f3effa;
  margin: 0;
}

.inquiry-subtitle {
  color: #b5a9cc;
  font-size: 0.875rem;
  margin-top: 0.55rem;
  letter-spacing: 0.06em;
}

.input-form {
  gap: 1.5rem;
}

.field-label {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.875rem;
  color: #d4af6a;
  letter-spacing: 0.12em;
  text-transform: none;
}

.domain-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
}

.domain-btn {
  background: rgba(18, 14, 29, 0.65);
  border: 1px solid rgba(196, 181, 253, 0.16);
  border-radius: 14px;
  padding: 0.9rem 0.65rem;
  color: #d7cce8;
  transition: border-color 0.22s ease, background-color 0.22s ease, transform 0.22s ease;
}

.domain-btn:hover {
  border-color: rgba(212, 175, 106, 0.45);
  background: rgba(45, 34, 72, 0.75);
  color: #ffffff;
}

.domain-btn.active {
  border-color: #d4af6a;
  background: rgba(139, 92, 246, 0.18);
  color: #ffffff;
  box-shadow: 0 0 0 1px rgba(212, 175, 106, 0.35);
}

.domain-icon {
  font-size: 1.25rem;
}

.domain-label {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.8125rem;
  letter-spacing: 0.08em;
}

.question-input {
  background: rgba(18, 14, 29, 0.74);
  border: 1px solid rgba(196, 181, 253, 0.18);
  border-radius: 14px;
  padding: 1rem 1.15rem;
  color: #f3effa;
  font-size: 0.9375rem;
  line-height: 1.7;
  transition: border-color 0.22s ease, box-shadow 0.22s ease, background-color 0.22s ease;
}

.question-input::placeholder {
  color: rgba(181, 169, 204, 0.55);
}

.question-input:focus {
  outline: none;
  border-color: #d4af6a;
  background: rgba(18, 14, 29, 0.9);
  box-shadow: 0 0 0 3px rgba(212, 175, 106, 0.14);
}

.start-btn {
  width: 100%;
  background: linear-gradient(135deg, #5e3a9e 0%, #3e246e 100%);
  border: 1px solid rgba(212, 175, 106, 0.5);
  color: #f8f4ff;
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.95rem;
  letter-spacing: 0.18em;
  padding: 0.95rem 2rem;
  border-radius: 14px;
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
}

.start-btn:not(:disabled):hover {
  transform: translateY(-2px);
  border-color: #d4af6a;
  box-shadow: 0 12px 28px -10px rgba(139, 92, 246, 0.55);
}

.draw-instruction,
.spread-name {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  color: #d4af6a;
}

.spread-question {
  color: #d7cce8;
}

@media (max-width: 640px) {
  .input-phase {
    padding: 1.65rem 1.15rem 1.5rem;
    border-radius: 16px;
  }
  .inquiry-title {
    font-size: 1.35rem;
  }
  .domain-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.65rem;
  }
}
</style>
