<template>
  <section class="sanctuary-selector">
    <!-- Sanctuary Header -->
    <div class="selector-masthead">
      <div class="masthead-ornament" aria-hidden="true">
        <span class="ornament-line"></span>
        <span class="ornament-star">✦</span>
        <span class="ornament-line"></span>
      </div>
      <h1 class="selector-title">静心观照 · 择一牌阵启示</h1>
      <p class="selector-subtitle">
        深呼吸三次，默念心中所惑，轻启属于此刻的紫微星穹牌阵
      </p>
    </div>

    <!-- Three Celestial Arch Cards (三扇圣殿拱门) -->
    <div class="arch-grid">
      <button
        v-for="mode in tarotModes"
        :key="mode.id"
        type="button"
        class="arch-card"
        :class="{ 'is-featured': mode.featured }"
        @click="$emit('select', mode.id)"
      >
        <!-- Inner Celestial Arch Frame -->
        <div class="arch-inner">
          <div class="arch-top-meta">
            <span class="arch-roman">{{ mode.roman }}</span>
            <span v-if="mode.badge" class="arch-badge">{{ mode.badge }}</span>
          </div>

          <!-- Custom Line-Art Celestial Emblem -->
          <div class="arch-emblem-ring" aria-hidden="true">
            <!-- Daily: Crescent & Star -->
            <svg v-if="mode.id === 'daily'" viewBox="0 0 64 64" fill="none" stroke="currentColor" class="emblem-svg">
              <circle cx="32" cy="32" r="24" stroke-opacity="0.28" stroke-width="1" stroke-dasharray="2 3" />
              <path
                d="M39 39.5A14 14 0 0124.5 18a14 14 0 1018.5 18.5A13.9 13.9 0 0139 39.5z"
                stroke-width="1.6"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <path d="M44 16v6M41 19h6" stroke-width="1.5" stroke-linecap="round" />
            </svg>

            <!-- Inquiry: Eight-Point Star & Compass -->
            <svg v-else-if="mode.id === 'inquiry'" viewBox="0 0 64 64" fill="none" stroke="currentColor" class="emblem-svg">
              <circle cx="32" cy="32" r="24" stroke-opacity="0.28" stroke-width="1" />
              <polygon
                points="32,12 36.5,27.5 52,32 36.5,36.5 32,52 27.5,36.5 12,32 27.5,27.5"
                stroke-width="1.5"
                stroke-linejoin="round"
              />
              <circle cx="32" cy="32" r="4" stroke-width="1.5" />
            </svg>

            <!-- Celtic Cross: Cross inside Halo -->
            <svg v-else viewBox="0 0 64 64" fill="none" stroke="currentColor" class="emblem-svg">
              <circle cx="32" cy="28" r="14" stroke-width="1.5" />
              <circle cx="32" cy="28" r="22" stroke-opacity="0.28" stroke-width="1" stroke-dasharray="3 3" />
              <path d="M32 10v44M14 28h36" stroke-width="1.6" stroke-linecap="round" />
            </svg>
          </div>

          <h2 class="arch-title">{{ mode.title }}</h2>
          <p class="arch-spread">{{ mode.spread }}</p>
          <p class="arch-desc">{{ mode.description }}</p>

          <div class="arch-cta">
            <span>步入牌阵</span>
            <ChevronRight :size="15" class="cta-arrow" />
          </div>
        </div>
      </button>
    </div>

    <!-- Bottom Ritual Bar: History Archive -->
    <div class="sanctuary-footer">
      <button
        type="button"
        class="archive-bar-btn"
        @click="$emit('select', 'history')"
      >
        <ScrollText :size="16" class="archive-icon" />
        <span>翻阅过往占卜手札</span>
        <ChevronRight :size="15" class="archive-arrow" />
      </button>
    </div>
  </section>
</template>

<script setup lang="ts">
import { ChevronRight, ScrollText } from 'lucide-vue-next'

defineEmits<{
  (e: 'select', mode: 'daily' | 'inquiry' | 'celtic_cross' | 'history'): void
}>()

interface TarotModeItem {
  id: 'daily' | 'inquiry' | 'celtic_cross'
  roman: string
  title: string
  spread: string
  description: string
  badge?: string
  featured?: boolean
}

const tarotModes: TarotModeItem[] = [
  {
    id: 'daily',
    roman: 'I',
    title: '每日指引',
    spread: '单张牌阵 · 今日能量',
    description: '抽取一张日运主牌，映照今日气场、行动契机与内在提醒。',
  },
  {
    id: 'inquiry',
    roman: 'II',
    title: '专项问答',
    spread: '3–5 张牌阵 · 解惑问事',
    description: '针对感情、事业或具体抉择展开多牌推演，厘清因果脉络。',
    badge: '常用',
    featured: true,
  },
  {
    id: 'celtic_cross',
    roman: 'III',
    title: '凯尔特十字',
    spread: '10 张经典牌阵 · 全盘推演',
    description: '源自古典神秘学的十牌深层结构，全面洞察潜意识与长远走向。',
    badge: '高阶',
  },
]
</script>

<style scoped>
.sanctuary-selector {
  max-width: 1060px;
  margin: 0 auto;
  padding: 1.75rem 1.25rem 2.5rem;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* Masthead */
.selector-masthead {
  text-align: center;
  max-width: 560px;
  margin-bottom: 2.5rem;
}

.masthead-ornament {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 0.9rem;
}

.ornament-line {
  width: 44px;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(212, 175, 106, 0.65), transparent);
}

.ornament-star {
  color: #d4af6a;
  font-size: 0.75rem;
}

.selector-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: clamp(1.5rem, 3.2vw, 2.15rem);
  font-weight: 600;
  letter-spacing: 0.14em;
  color: #f3effa;
  margin: 0 0 0.65rem;
}

.selector-subtitle {
  font-size: 0.875rem;
  line-height: 1.7;
  color: #b5a9cc;
  margin: 0;
}

/* Three Celestial Arch Cards */
.arch-grid {
  width: 100%;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.5rem;
  align-items: stretch;
}

.arch-card {
  position: relative;
  text-align: center;
  background: linear-gradient(180deg, rgba(38, 29, 62, 0.92) 0%, rgba(24, 18, 39, 0.95) 100%);
  border: 1px solid rgba(212, 175, 106, 0.25);
  border-radius: 140px 140px 18px 18px;
  padding: 10px;
  cursor: pointer;
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease, box-shadow 0.28s ease;
  box-shadow: 0 12px 32px -16px rgba(5, 3, 12, 0.85);
}

.arch-card.is-featured {
  border-color: rgba(212, 175, 106, 0.5);
  background: linear-gradient(180deg, rgba(50, 36, 82, 0.94) 0%, rgba(26, 19, 44, 0.96) 100%);
}

.arch-card:hover {
  transform: translateY(-6px);
  border-color: rgba(212, 175, 106, 0.8);
  box-shadow:
    0 20px 44px -18px rgba(5, 3, 12, 0.95),
    0 0 28px -8px rgba(167, 139, 250, 0.35);
}

.arch-inner {
  height: 100%;
  border: 1px solid rgba(196, 181, 253, 0.16);
  border-radius: 132px 132px 12px 12px;
  padding: 2rem 1.5rem 1.65rem;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.arch-top-meta {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  min-height: 22px;
  margin-bottom: 1.1rem;
}

.arch-roman {
  font-family: Georgia, serif;
  font-size: 0.75rem;
  letter-spacing: 0.2em;
  color: rgba(212, 175, 106, 0.85);
}

.arch-badge {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.6875rem;
  padding: 2px 8px;
  border-radius: 9999px;
  background: rgba(196, 181, 253, 0.14);
  border: 1px solid rgba(196, 181, 253, 0.35);
  color: #e9e0ff;
  letter-spacing: 0.08em;
}

.arch-emblem-ring {
  width: 82px;
  height: 82px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(139, 92, 246, 0.22) 0%, rgba(18, 14, 29, 0.35) 75%);
  border: 1px solid rgba(212, 175, 106, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 1.35rem;
  color: #d4af6a;
  transition: transform 0.3s ease, border-color 0.3s ease;
}

.arch-card:hover .arch-emblem-ring {
  transform: scale(1.06);
  border-color: #d4af6a;
}

.emblem-svg {
  width: 48px;
  height: 48px;
}

.arch-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1.25rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: #f6f2fc;
  margin: 0 0 0.35rem;
}

.arch-spread {
  font-size: 0.75rem;
  letter-spacing: 0.1em;
  color: #d4af6a;
  margin: 0 0 0.85rem;
}

.arch-desc {
  font-size: 0.8125rem;
  line-height: 1.75;
  color: #b5a9cc;
  margin: 0 0 1.5rem;
  flex: 1;
}

.arch-cta {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.5rem 1.15rem;
  border-radius: 9999px;
  background: rgba(196, 181, 253, 0.1);
  border: 1px solid rgba(212, 175, 106, 0.32);
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.8125rem;
  letter-spacing: 0.12em;
  color: #f3effa;
  transition: background-color 0.2s ease, border-color 0.2s ease;
}

.arch-card:hover .arch-cta {
  background: rgba(212, 175, 106, 0.2);
  border-color: #d4af6a;
  color: #ffffff;
}

.cta-arrow {
  transition: transform 0.2s ease;
}

.arch-card:hover .cta-arrow {
  transform: translateX(3px);
}

/* Footer Archive Entry */
.sanctuary-footer {
  margin-top: 2rem;
}

.archive-bar-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  padding: 0.65rem 1.35rem;
  border-radius: 9999px;
  background: rgba(30, 23, 48, 0.82);
  border: 1px solid rgba(196, 181, 253, 0.22);
  color: #d7cce8;
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 0.8125rem;
  letter-spacing: 0.1em;
  cursor: pointer;
  transition: border-color 0.2s ease, background-color 0.2s ease, color 0.2s ease;
}

.archive-bar-btn:hover {
  border-color: rgba(212, 175, 106, 0.55);
  background: rgba(45, 34, 72, 0.9);
  color: #ffffff;
}

.archive-icon {
  color: #d4af6a;
}

.archive-arrow {
  color: #b5a9cc;
}

/* Responsive (Tablet & 375px Mobile) */
@media (max-width: 860px) {
  .arch-grid {
    grid-template-columns: 1fr;
    max-width: 420px;
    gap: 1rem;
  }

  .arch-card {
    border-radius: 20px;
    padding: 8px;
  }

  .arch-inner {
    border-radius: 14px;
    padding: 1.35rem 1.25rem;
  }

  .arch-emblem-ring {
    width: 64px;
    height: 64px;
    margin-bottom: 0.9rem;
  }

  .emblem-svg {
    width: 38px;
    height: 38px;
  }

  .arch-desc {
    margin-bottom: 1rem;
  }
}

@media (max-width: 480px) {
  .sanctuary-selector {
    padding: 1rem 0.9rem 2rem;
  }
  .selector-masthead {
    margin-bottom: 1.5rem;
  }
  .selector-subtitle {
    font-size: 0.8125rem;
  }
}
</style>
