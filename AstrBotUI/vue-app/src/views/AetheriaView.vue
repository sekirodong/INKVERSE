<template>
  <div class="aetheria-sanctuary">
    <!-- Celestial Amethyst Backdrop -->
    <div class="sanctuary-backdrop" aria-hidden="true"></div>
    <div class="sanctuary-stars" aria-hidden="true"></div>

    <!-- Sanctuary Header -->
    <header class="sanctuary-header safe-area-top">
      <div class="header-inner">
        <button
          type="button"
          class="header-back-btn"
          :aria-label="currentMode === 'select' ? '返回墨见浮生首页' : '返回牌阵选择'"
          @click="goBack"
        >
          <ArrowLeft :size="16" />
          <span class="back-label">{{ currentMode === 'select' ? '返回' : '牌阵' }}</span>
        </button>

        <div class="header-brand">
          <svg class="brand-crescent" viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="1.5"
              d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
            />
          </svg>
          <div class="brand-titles">
            <span class="brand-name">AETHERIA</span>
            <span class="brand-sub">{{ activeModeLabel }}</span>
          </div>
        </div>

        <button
          type="button"
          class="header-history-btn"
          :class="{ 'is-active': currentMode === 'history' }"
          @click="toggleHistory"
        >
          <ScrollText :size="15" />
          <span class="history-label">占卜手札</span>
        </button>
      </div>
    </header>

    <!-- Main Sanctuary Stage -->
    <main class="sanctuary-stage">
      <Transition name="sanctuary-fade" mode="out-in">
        <!-- 牌阵拱门选择 -->
        <TarotModeSelector
          v-if="currentMode === 'select'"
          key="select"
          @select="handleModeSelect"
        />

        <!-- 每日指引视图 -->
        <DailyReadingView
          v-else-if="currentMode === 'daily'"
          key="daily"
          @back="currentMode = 'select'"
        />

        <!-- 专项问答视图 -->
        <InquiryView
          v-else-if="currentMode === 'inquiry'"
          key="inquiry"
          @back="currentMode = 'select'"
        />

        <!-- 凯尔特十字牌阵 -->
        <CelticCrossView
          v-else-if="currentMode === 'celtic_cross'"
          key="celtic_cross"
          @back="currentMode = 'select'"
        />

        <!-- 占卜手札（历史记录） -->
        <TarotHistoryPanel
          v-else-if="currentMode === 'history'"
          key="history"
          @back="currentMode = 'select'"
        />
      </Transition>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft, ScrollText } from 'lucide-vue-next'
import TarotModeSelector from '@/components/TarotModeSelector.vue'
import DailyReadingView from '@/components/DailyReadingView.vue'
import InquiryView from '@/components/InquiryView.vue'
import CelticCrossView from '@/components/tarot/CelticCrossView.vue'
import TarotHistoryPanel from '@/components/TarotHistoryPanel.vue'

type TarotMode = 'select' | 'daily' | 'inquiry' | 'celtic_cross' | 'history'

const router = useRouter()
const currentMode = ref<TarotMode>('select')

const activeModeLabel = computed(() => {
  switch (currentMode.value) {
    case 'daily':
      return '每日指引'
    case 'inquiry':
      return '专项问答'
    case 'celtic_cross':
      return '凯尔特十字'
    case 'history':
      return '占卜手札'
    default:
      return '塔罗灵视'
  }
})

function handleModeSelect(mode: 'daily' | 'inquiry' | 'celtic_cross' | 'history') {
  currentMode.value = mode
}

function toggleHistory() {
  currentMode.value = currentMode.value === 'history' ? 'select' : 'history'
}

const goBack = () => {
  if (currentMode.value === 'select') {
    router.push('/dashboard')
  } else {
    currentMode.value = 'select'
  }
}
</script>

<style scoped>
/* ==========================================================================
 * Direction 1: 紫微星穹 · 圣殿拱门 (Celestial Amethyst Sanctuary)
 * ========================================================================== */
.aetheria-sanctuary {
  --tarot-abyss: #120e1d;
  --tarot-velvet: #1e1730;
  --tarot-velvet-hover: #281f3f;
  --tarot-lavender: #c4b5fd;
  --tarot-gold: #d4af6a;
  --tarot-gold-soft: rgba(212, 175, 106, 0.24);
  --tarot-text: #f3effa;
  --tarot-muted: #b5a9cc;

  position: relative;
  min-height: 100vh;
  background-color: var(--tarot-abyss);
  color: var(--tarot-text);
  font-family: var(--font-sans-clean, 'PingFang SC', 'Noto Sans SC', sans-serif);
  overflow-x: hidden;
}

.sanctuary-backdrop {
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background:
    radial-gradient(ellipse 75% 55% at 50% -10%, rgba(109, 68, 178, 0.34) 0%, transparent 65%),
    radial-gradient(ellipse 60% 45% at 85% 95%, rgba(88, 49, 145, 0.22) 0%, transparent 65%),
    linear-gradient(180deg, #171226 0%, #120e1d 60%, #0d0a16 100%);
}

.sanctuary-stars {
  position: fixed;
  inset: 0;
  z-index: 1;
  pointer-events: none;
  opacity: 0.28;
  background-image:
    radial-gradient(rgba(212, 175, 106, 0.7) 1px, transparent 0),
    radial-gradient(rgba(196, 181, 253, 0.45) 1px, transparent 0);
  background-size: 56px 56px, 84px 84px;
  background-position: 0 0, 28px 34px;
}

/* Header */
.sanctuary-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(18, 14, 29, 0.86);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(212, 175, 106, 0.2);
}

.header-inner {
  max-width: 1180px;
  margin: 0 auto;
  height: 64px;
  padding: 0 1rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.header-back-btn,
.header-history-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.45rem 0.85rem;
  border-radius: 9999px;
  background: rgba(196, 181, 253, 0.08);
  border: 1px solid rgba(212, 175, 106, 0.26);
  color: var(--tarot-text);
  font-size: 0.8125rem;
  cursor: pointer;
  transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease;
}

.header-back-btn:hover,
.header-history-btn:hover {
  background: rgba(196, 181, 253, 0.16);
  border-color: rgba(212, 175, 106, 0.55);
  color: #ffffff;
}

.header-history-btn.is-active {
  background: rgba(212, 175, 106, 0.18);
  border-color: var(--tarot-gold);
  color: var(--tarot-gold);
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  min-width: 0;
}

.brand-crescent {
  width: 22px;
  height: 22px;
  color: var(--tarot-gold);
  flex-shrink: 0;
}

.brand-titles {
  display: flex;
  align-items: baseline;
  gap: 0.5rem;
  white-space: nowrap;
}

.brand-name {
  font-family: var(--font-serif-ink, Georgia, serif);
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0.22em;
  color: var(--tarot-text);
}

.brand-sub {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.8125rem;
  letter-spacing: 0.14em;
  color: var(--tarot-gold);
}

/* Main Stage */
.sanctuary-stage {
  position: relative;
  z-index: 10;
  min-height: 100vh;
  padding-top: 76px;
  padding-bottom: 3rem;
}

/* Transitions */
.sanctuary-fade-enter-active,
.sanctuary-fade-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.sanctuary-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.sanctuary-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@media (max-width: 520px) {
  .header-inner {
    height: 58px;
    padding: 0 0.75rem;
  }
  .brand-name {
    display: none;
  }
  .brand-sub {
    font-size: 0.95rem;
    letter-spacing: 0.16em;
  }
  .header-back-btn,
  .header-history-btn {
    padding: 0.4rem 0.65rem;
    font-size: 0.75rem;
  }
  .sanctuary-stage {
    padding-top: 66px;
  }
}
</style>
