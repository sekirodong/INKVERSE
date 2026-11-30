<template>
  <div class="history-panel">
    <!-- Header -->
    <div class="history-header">
      <button class="back-btn" @click="$emit('back')">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M19 12H5M12 19l-7-7 7-7"/>
        </svg>
      </button>
      <h2 class="history-title">📜 占卜记录</h2>
    </div>

    <!-- Mode Tabs -->
    <div class="mode-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: currentMode === 'all' }" 
        @click="switchMode('all')"
      >全部</button>
      <button 
        class="tab-btn" 
        :class="{ active: currentMode === 'inquiry' }" 
        @click="switchMode('inquiry')"
      >专项问答</button>
      <button 
        class="tab-btn" 
        :class="{ active: currentMode === 'celtic_cross' }" 
        @click="switchMode('celtic_cross')"
      >凯尔特十字</button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <span>加载中...</span>
    </div>

    <!-- Empty -->
    <div v-else-if="records.length === 0" class="empty-state">
      <div class="empty-icon">🔮</div>
      <p>暂无占卜记录</p>
      <p class="empty-hint">完成一次专项问答或凯尔特十字后<br/>记录将自动保存在这里</p>
    </div>

    <!-- Records List -->
    <div v-else class="records-list">
      <div
        v-for="record in records"
        :key="record.id"
        class="record-card"
        @click="toggleDetail(record.id)"
      >
        <div class="record-header">
          <span class="record-mode">{{ modeLabel(record.mode) }}</span>
          <span class="record-time">{{ formatTime(record.created_at) }}</span>
        </div>
        <div class="record-question" v-if="record.question">
          「{{ record.question }}」
        </div>
        <div class="record-cards">
          <span
            v-for="(card, idx) in record.cards"
            :key="idx"
            class="card-tag"
          >
            {{ card.name }}{{ card.isReversed ? '(逆)' : '' }}
          </span>
        </div>

        <!-- Expanded detail -->
        <transition name="slide">
          <div v-if="expandedId === record.id" class="record-detail">
            <div class="detail-section" v-if="record.verdict">
              <span class="verdict-badge" :class="record.verdict">
                {{ verdictLabel(record.verdict) }}
              </span>
            </div>
            <div class="detail-section" v-if="record.cards && record.cards.length && record.cards[0].interpretation">
              <div class="detail-label">✦ 抽牌解析</div>
              <div class="detail-text cards-interpretation">
                <div v-for="(card, idx) in record.cards" :key="idx" class="card-detail-item">
                  <span class="card-detail-name">【{{ card.position || '牌位' }}】{{ card.name }}{{ card.isReversed ? '(逆)' : '' }}</span>：
                  <span>{{ card.interpretation }}</span>
                </div>
              </div>
            </div>
            <div class="detail-section" v-if="record.interpretation">
              <div class="detail-label">✦ 解读摘要</div>
              <div class="detail-text">{{ record.interpretation }}</div>
            </div>
          </div>
        </transition>
      </div>

      <!-- Load more -->
      <button
        v-if="hasMore"
        class="load-more-btn"
        @click.stop="loadMore"
        :disabled="loadingMore"
      >
        {{ loadingMore ? '加载中...' : '加载更多' }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '@/services/api'

defineEmits<{
  (e: 'back'): void
}>()

interface TarotRecord {
  id: number
  mode: string
  question: string
  spread_type: string
  cards: Array<{ name: string; isReversed?: boolean; position?: string; interpretation?: string }>
  interpretation: string
  verdict: string
  created_at: string
}

const loading = ref(true)
const loadingMore = ref(false)
const records = ref<TarotRecord[]>([])
const expandedId = ref<number | null>(null)
const currentPage = ref(1)
const totalPages = ref(1)
const hasMore = ref(false)
const currentMode = ref('all')

function modeLabel(mode: string): string {
  const map: Record<string, string> = {
    inquiry: '🔮 专项问答',
    celtic_cross: '🌌 凯尔特十字',
  }
  return map[mode] || mode
}

function verdictLabel(v: string): string {
  const map: Record<string, string> = {
    yes: '✅ 积极',
    no: '⚠️ 谨慎',
    maybe: '🔄 观望',
  }
  return map[v] || v
}

function formatTime(iso: string): string {
  const d = new Date(iso)
  const now = new Date()
  const diff = now.getTime() - d.getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 1) return '刚刚'
  if (mins < 60) return `${mins}分钟前`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}小时前`
  const days = Math.floor(hours / 24)
  if (days < 7) return `${days}天前`
  return `${d.getMonth() + 1}/${d.getDate()}`
}

function toggleDetail(id: number) {
  expandedId.value = expandedId.value === id ? null : id
}

async function fetchRecords(page = 1) {
  try {
    const res = await api.tarotHistory.getList(page, 10, currentMode.value)
    if (res.ok && res.data) {
      const d = res.data as any
      if (page === 1) {
        records.value = d.items || []
      } else {
        records.value.push(...(d.items || []))
      }
      currentPage.value = d.page || 1
      totalPages.value = d.pages || 1
      hasMore.value = currentPage.value < totalPages.value
    }
  } catch (err) {
    console.error('加载占卜记录失败:', err)
  }
}

async function switchMode(mode: string) {
  if (currentMode.value === mode) return
  currentMode.value = mode
  loading.value = true
  records.value = []
  await fetchRecords(1)
  loading.value = false
}

async function loadMore() {
  loadingMore.value = true
  await fetchRecords(currentPage.value + 1)
  loadingMore.value = false
}

onMounted(async () => {
  await fetchRecords()
  loading.value = false
})
</script>

<style scoped>
.history-panel {
  width: 100%;
  max-width: 600px;
  margin: 0 auto;
  padding: 1.5rem 1rem;
  min-height: 60vh;
}

.history-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.back-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(251, 191, 36, 0.3);
  color: #fbbf24;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
}

.back-btn:hover {
  background: rgba(251, 191, 36, 0.15);
}

.history-title {
  font-size: 1.25rem;
  color: #fef3c7;
  letter-spacing: 0.08em;
  margin: 0;
}

/* Mode Tabs */
.mode-tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
  padding: 0.25rem;
  background: rgba(15, 23, 42, 0.4);
  border-radius: 9999px;
  border: 1px solid rgba(251, 191, 36, 0.1);
  overflow-x: auto;
}

.tab-btn {
  flex: 1;
  padding: 0.5rem 1rem;
  border-radius: 9999px;
  background: transparent;
  border: none;
  color: rgba(251, 191, 36, 0.5);
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.3s;
}

.tab-btn:hover {
  color: rgba(251, 191, 36, 0.8);
}

.tab-btn.active {
  background: rgba(251, 191, 36, 0.15);
  color: #fbbf24;
  box-shadow: inset 0 0 8px rgba(251, 191, 36, 0.2);
}

/* Loading */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
  padding: 4rem 0;
  color: rgba(251, 191, 36, 0.7);
}

.spinner {
  width: 32px;
  height: 32px;
  border: 2px solid rgba(251, 191, 36, 0.2);
  border-top-color: #fbbf24;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Empty */
.empty-state {
  text-align: center;
  padding: 4rem 1rem;
  color: rgba(251, 191, 36, 0.5);
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.empty-state p {
  margin: 0.25rem 0;
}

.empty-hint {
  font-size: 0.8rem;
  color: rgba(251, 191, 36, 0.35);
  line-height: 1.6;
  margin-top: 0.75rem !important;
}

/* Records List */
.records-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.record-card {
  background: rgba(15, 23, 42, 0.5);
  border: 1px solid rgba(251, 191, 36, 0.15);
  border-radius: 1rem;
  padding: 1rem 1.25rem;
  cursor: pointer;
  transition: all 0.25s ease;
}

.record-card:hover {
  border-color: rgba(251, 191, 36, 0.35);
  background: rgba(15, 23, 42, 0.7);
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.record-mode {
  font-size: 0.8rem;
  font-weight: 600;
  color: #fbbf24;
}

.record-time {
  font-size: 0.7rem;
  color: rgba(226, 232, 240, 0.4);
}

.record-question {
  font-size: 0.85rem;
  color: #e2e8f0;
  margin-bottom: 0.5rem;
  line-height: 1.4;
}

.record-cards {
  display: flex;
  flex-wrap: wrap;
  gap: 0.375rem;
}

.card-tag {
  font-size: 0.65rem;
  padding: 0.125rem 0.5rem;
  background: rgba(251, 191, 36, 0.1);
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 9999px;
  color: rgba(251, 191, 36, 0.8);
  white-space: nowrap;
}

/* Detail expansion */
.record-detail {
  margin-top: 0.75rem;
  padding-top: 0.75rem;
  border-top: 1px solid rgba(251, 191, 36, 0.1);
}

.detail-section {
  margin-bottom: 0.75rem;
}

.detail-label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #fbbf24;
  margin-bottom: 0.375rem;
}

.detail-text {
  font-size: 0.8rem;
  color: rgba(226, 232, 240, 0.7);
  line-height: 1.6;
  white-space: pre-wrap;
}

.card-detail-item {
  margin-bottom: 0.75rem;
}

.card-detail-name {
  color: #fbbf24;
  font-weight: 600;
}

.verdict-badge {
  display: inline-block;
  font-size: 0.75rem;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-weight: 600;
}

.verdict-badge.yes {
  background: rgba(34, 197, 94, 0.15);
  color: #4ade80;
  border: 1px solid rgba(34, 197, 94, 0.3);
}

.verdict-badge.no {
  background: rgba(239, 68, 68, 0.15);
  color: #f87171;
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.verdict-badge.maybe {
  background: rgba(251, 191, 36, 0.15);
  color: #fbbf24;
  border: 1px solid rgba(251, 191, 36, 0.3);
}

/* Slide transition */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
  overflow: hidden;
}

.slide-enter-from,
.slide-leave-to {
  max-height: 0;
  opacity: 0;
  margin-top: 0;
  padding-top: 0;
}

.slide-enter-to,
.slide-leave-from {
  max-height: 5000px;
  opacity: 1;
}

/* Load more */
.load-more-btn {
  margin: 0.5rem auto;
  padding: 0.5rem 1.5rem;
  background: rgba(251, 191, 36, 0.08);
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 9999px;
  color: rgba(251, 191, 36, 0.7);
  font-size: 0.8rem;
  cursor: pointer;
  transition: all 0.2s;
}

.load-more-btn:hover:not(:disabled) {
  background: rgba(251, 191, 36, 0.15);
}

.load-more-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Mobile responsive */
@media (max-width: 480px) {
  .history-panel {
    padding: 1rem 0.75rem;
  }

  .record-card {
    padding: 0.875rem 1rem;
  }
}
</style>
