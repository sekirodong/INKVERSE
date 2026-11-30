<template>
  <div class="omikuji-stage">
    <!-- Loading State -->
    <Transition name="ink-fade" mode="out-in">
      <div v-if="phase === 'loading'" class="stage-loading">
        <div class="ink-spinner" aria-hidden="true"></div>
        <p class="stage-muted">正在启封签筒…</p>
      </div>

      <!-- Bamboo Shaker (Idle / Shaking / Popped) -->
      <div
        v-else-if="phase === 'idle' || phase === 'shaking' || phase === 'popped'"
        class="shaker-stage"
      >
        <button
          type="button"
          class="shaker-trigger"
          :class="{ 'is-idle': phase === 'idle', 'is-shaking': phase === 'shaking' }"
          :disabled="phase !== 'idle'"
          :aria-label="phase === 'idle' ? '轻摇竹筒求取今日一签' : '正在求签'"
          @click="handleShake"
        >
          <div class="cylinder-rig" :class="{ 'ritual-float': phase === 'idle', 'ritual-sway': phase === 'shaking' }">
            <!-- Back Rim -->
            <div class="cylinder-back-rim" aria-hidden="true"></div>

            <!-- Bamboo Slips Inside -->
            <div class="slips-cluster" :class="{ 'slips-rattle': phase === 'shaking' }" aria-hidden="true">
              <div class="bamboo-slip slip-left"></div>
              <div class="bamboo-slip slip-center"></div>
              <div class="bamboo-slip slip-right"></div>

              <!-- Emerging Hero Slip -->
              <div class="hero-slip" :class="{ 'slip-emerge': phase === 'popped' }">
                <span class="hero-slip-seal">签</span>
                <span class="hero-slip-text">{{ heroSlipLabel }}</span>
              </div>
            </div>

            <!-- Cylinder Body (Celadon Bamboo) -->
            <div class="cylinder-body">
              <div class="bamboo-node-line top-node"></div>
              <div class="seal-plaque">
                <div class="seal-plaque-inner">福</div>
              </div>
              <div class="bamboo-node-line bottom-node"></div>
            </div>

            <!-- Rim Accents -->
            <div class="cylinder-front-rim" aria-hidden="true"></div>
            <div class="cylinder-base-rim" aria-hidden="true"></div>
          </div>

          <!-- Soft Ink Ground Shadow -->
          <div class="ink-shadow" :class="{ 'shadow-active': phase === 'shaking' }" aria-hidden="true"></div>
        </button>

        <!-- Action Prompt / Status -->
        <div class="stage-caption">
          <p v-if="phase === 'idle'" class="caption-cta">
            <span class="caption-dot" aria-hidden="true"></span>
            轻触竹筒 · 摇取今日一签
          </p>
          <p v-else-if="phase === 'shaking'" class="caption-status">
            静心凝神，签文将出…
          </p>
          <p v-else class="caption-status is-highlight">
            已得一签 · {{ drawnResult?.title }}
          </p>
        </div>

        <!-- Inline Error Banner (replaces window.alert) -->
        <p v-if="errorMessage" role="alert" class="stage-error">
          {{ errorMessage }}
        </p>
      </div>

      <!-- Result Card (Unclaimed) -->
      <div v-else-if="phase === 'result' && drawnResult" class="slip-card">
        <div class="slip-card-top">
          <span class="song-seal slip-card-seal">今日签文</span>
          <div class="slip-stars" :aria-label="`运势星级 ${drawnResult.stars} 颗星`">
            <span
              v-for="i in 5"
              :key="i"
              class="slip-star"
              :class="{ filled: i <= drawnResult.stars }"
            >✦</span>
          </div>
        </div>

        <h3 class="slip-title">{{ drawnResult.title }}</h3>

        <blockquote class="slip-quote">
          {{ drawnResult.story?.text }}
        </blockquote>

        <div class="yiji-grid">
          <div class="yiji-col is-yi">
            <span class="yiji-badge yi-badge">宜</span>
            <ul class="yiji-list">
              <li v-for="(item, idx) in drawnResult.story?.yi" :key="idx">{{ item }}</li>
            </ul>
          </div>
          <div class="yiji-col is-ji">
            <span class="yiji-badge ji-badge">忌</span>
            <ul class="yiji-list">
              <li v-for="(item, idx) in drawnResult.story?.ji" :key="idx">{{ item }}</li>
            </ul>
          </div>
        </div>

        <button type="button" class="claim-btn" @click="claimReward">
          收入囊中 · 领 +{{ drawnResult.coins }} 墨币
        </button>
      </div>

      <!-- Claimed Card (Saved Today's Blessing) -->
      <div v-else-if="phase === 'claimed'" class="slip-card is-claimed">
        <div class="slip-card-top">
          <span class="claimed-tag">今日已签</span>
          <span v-if="totalCoins > 0" class="claimed-coins">当前墨币 {{ totalCoins }}</span>
        </div>

        <h3 class="slip-title">{{ lastBlessings?.title || '今日吉签' }}</h3>

        <blockquote v-if="lastBlessings?.text" class="slip-quote">
          {{ lastBlessings.text }}
        </blockquote>

        <div v-if="lastBlessings?.yi?.length || lastBlessings?.ji?.length" class="yiji-grid">
          <div class="yiji-col is-yi">
            <span class="yiji-badge yi-badge">宜</span>
            <ul class="yiji-list">
              <li v-for="(item, idx) in lastBlessings?.yi" :key="idx">{{ item }}</li>
            </ul>
          </div>
          <div class="yiji-col is-ji">
            <span class="yiji-badge ji-badge">忌</span>
            <ul class="yiji-list">
              <li v-for="(item, idx) in lastBlessings?.ji" :key="idx">{{ item }}</li>
            </ul>
          </div>
        </div>

        <p class="claimed-footnote">明日辰时，可再启新签</p>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import api from '../services/api'

interface Story {
  text: string
  yi: string[]
  ji: string[]
}

interface DrawnResult {
  title: string
  stars: number
  icon: string
  coins: number
  story: Story
  stateKey: string
  storyIndex: number
}

interface LastBlessings {
  icon: string
  title: string
  text: string
  yi: string[]
  ji: string[]
}

interface CheckinStatus {
  checked_in_today: boolean
  pending_coins: number
  total_coins: number
  is_admin?: boolean
  last_fortune?: {
    fortune_key: string
    title: string
    stars: number
    icon: string
    coins: number
    story_text: string
    yi: string[]
    ji: string[]
    story_index: number
  }
}

type Phase = 'loading' | 'idle' | 'shaking' | 'popped' | 'result' | 'claimed'

const phase = ref<Phase>('loading')
const drawnResult = ref<DrawnResult | null>(null)
const lastBlessings = ref<LastBlessings | null>(null)
const totalCoins = ref<number>(0)
const isAdmin = ref<boolean>(false)
const errorMessage = ref<string>('')

const heroSlipLabel = computed(() => {
  const title = drawnResult.value?.title || '上吉'
  return title.length > 4 ? title.slice(0, 4) : title
})

onMounted(async () => {
  const savedBlessings = localStorage.getItem('lastBlessings')
  if (savedBlessings) {
    try {
      lastBlessings.value = JSON.parse(savedBlessings)
    } catch {
      // Ignore malformed cache
    }
  }

  try {
    const response = (await api.metaphysics.getCheckinStatus()) as {
      success?: boolean
      ok?: boolean
      data?: CheckinStatus
      message?: string
    }

    if ((response.success || response.ok) && response.data) {
      const status = response.data
      totalCoins.value = status.total_coins || 0
      isAdmin.value = status.is_admin || false

      if (status.checked_in_today && !isAdmin.value) {
        if (status.last_fortune) {
          lastBlessings.value = {
            icon: status.last_fortune.icon || '',
            title: status.last_fortune.title || '今日吉签',
            text: status.last_fortune.story_text || '',
            yi: status.last_fortune.yi || [],
            ji: status.last_fortune.ji || [],
          }
          localStorage.setItem('lastBlessings', JSON.stringify(lastBlessings.value))
        }
        phase.value = 'claimed'
      } else if (status.pending_coins > 0 && status.last_fortune) {
        drawnResult.value = {
          title: status.last_fortune.title || '小确幸',
          stars: status.last_fortune.stars || 3,
          icon: status.last_fortune.icon || '',
          coins: status.last_fortune.coins || 0,
          story: {
            text: status.last_fortune.story_text || '',
            yi: status.last_fortune.yi || [],
            ji: status.last_fortune.ji || [],
          },
          stateKey: status.last_fortune.fortune_key || 'small_luck',
          storyIndex: status.last_fortune.story_index || 0,
        }
        phase.value = 'result'
      } else {
        phase.value = 'idle'
      }
    } else {
      phase.value = 'idle'
    }
  } catch (error) {
    console.error('[OmikujiCheckIn] 获取签到状态失败:', error)
    phase.value = 'idle'
  }
})

const drawFortune = async (): Promise<DrawnResult> => {
  const response = (await api.metaphysics.drawOmikuji()) as {
    success?: boolean
    ok?: boolean
    data?: {
      fortune: {
        title: string
        stars: number
        icon: string
        coins: number
        story: Story
        state_key: string
        story_index: number
      }
    }
    message?: string
  }

  if ((response.success || response.ok) && response.data?.fortune) {
    const fortune = response.data.fortune
    return {
      title: fortune.title,
      stars: fortune.stars,
      icon: fortune.icon,
      coins: fortune.coins,
      story: fortune.story,
      stateKey: fortune.state_key,
      storyIndex: fortune.story_index,
    }
  }
  throw new Error(response.message || '抽签失败，请稍后重试')
}

const handleShake = async () => {
  if (phase.value !== 'idle') return

  errorMessage.value = ''
  phase.value = 'shaking'

  // Ritual sway duration (1.1s) in parallel with draw request
  const minDelay = new Promise((resolve) => setTimeout(resolve, 1100))

  try {
    const [result] = await Promise.all([drawFortune(), minDelay])
    drawnResult.value = result

    phase.value = 'popped'
    await new Promise((resolve) => setTimeout(resolve, 850))

    phase.value = 'result'
  } catch (error: any) {
    console.error('[OmikujiCheckIn] 抽签失败:', error)
    try {
      const statusResponse = (await api.metaphysics.getCheckinStatus()) as {
        success?: boolean
        ok?: boolean
        data?: CheckinStatus
      }
      if ((statusResponse.success || statusResponse.ok) && statusResponse.data) {
        const status = statusResponse.data
        if (status.checked_in_today && !isAdmin.value) {
          if (status.last_fortune) {
            lastBlessings.value = {
              icon: status.last_fortune.icon || '',
              title: status.last_fortune.title || '今日吉签',
              text: status.last_fortune.story_text || '',
              yi: status.last_fortune.yi || [],
              ji: status.last_fortune.ji || [],
            }
          }
          phase.value = 'claimed'
          return
        }
        if (status.pending_coins > 0 && status.last_fortune) {
          drawnResult.value = {
            title: status.last_fortune.title || '小确幸',
            stars: status.last_fortune.stars || 3,
            icon: status.last_fortune.icon || '',
            coins: status.last_fortune.coins || 0,
            story: {
              text: status.last_fortune.story_text || '',
              yi: status.last_fortune.yi || [],
              ji: status.last_fortune.ji || [],
            },
            stateKey: status.last_fortune.fortune_key || 'small_luck',
            storyIndex: status.last_fortune.story_index || 0,
          }
          phase.value = 'result'
          return
        }
      }
    } catch {
      // Fall through to inline error
    }
    phase.value = 'idle'
    errorMessage.value = error?.message || '求签暂不可用，请稍后再试'
  }
}

const claimReward = async () => {
  if (!drawnResult.value) return

  const blessings: LastBlessings = {
    icon: drawnResult.value.icon,
    title: drawnResult.value.title,
    text: drawnResult.value.story.text,
    yi: drawnResult.value.story.yi,
    ji: drawnResult.value.story.ji,
  }
  localStorage.setItem('lastBlessings', JSON.stringify(blessings))
  lastBlessings.value = blessings

  try {
    const response = (await api.metaphysics.claimOmikuji()) as {
      success?: boolean
      ok?: boolean
      data?: {
        claimed_coins: number
        total_coins: number
        message: string
        is_admin?: boolean
      }
    }

    if ((response.success || response.ok) && response.data) {
      totalCoins.value = response.data.total_coins
      if (isAdmin.value) {
        drawnResult.value = null
        phase.value = 'idle'
      } else {
        phase.value = 'claimed'
      }
    } else {
      phase.value = 'claimed'
    }
  } catch (error) {
    console.error('[OmikujiCheckIn] 领取奖励失败:', error)
    phase.value = 'claimed'
  }
}
</script>

<style scoped>
.omikuji-stage {
  width: 100%;
  min-height: 320px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0.75rem 0.25rem;
}

/* Loading */
.stage-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.75rem;
  padding: 2.5rem 0;
}

.ink-spinner {
  width: 28px;
  height: 28px;
  border: 2px solid rgba(31, 35, 38, 0.12);
  border-top-color: var(--brand-celadon, #4f7267);
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
}

.stage-muted {
  font-family: var(--font-serif-ink);
  font-size: 0.875rem;
  color: var(--text-muted, #757c82);
  letter-spacing: 0.1em;
}

/* Shaker Stage */
.shaker-stage {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

.shaker-trigger {
  position: relative;
  background: transparent;
  border: none;
  padding: 2.5rem 1.5rem 0.75rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
}

.shaker-trigger:disabled {
  cursor: default;
}

.cylinder-rig {
  position: relative;
  width: 148px;
  height: 196px;
  transform-origin: 50% 82%;
}

.ritual-float {
  animation: ritualFloat 4s ease-in-out infinite;
}

.ritual-sway {
  animation: ritualSway 0.42s ease-in-out infinite;
}

/* Back Rim */
.cylinder-back-rim {
  position: absolute;
  top: 0;
  left: 50%;
  transform: translateX(-50%);
  width: 122px;
  height: 26px;
  border-radius: 50%;
  background: #23332e;
  border: 2px solid #3c574e;
  z-index: 1;
}

/* Slips inside cylinder */
.slips-cluster {
  position: absolute;
  top: -22px;
  left: 50%;
  transform: translateX(-50%);
  width: 96px;
  height: 92px;
  z-index: 2;
  display: flex;
  justify-content: center;
}

.bamboo-slip {
  position: absolute;
  bottom: 8px;
  width: 14px;
  height: 76px;
  border-radius: 3px 3px 0 0;
  background: linear-gradient(180deg, #e7d8be 0%, #cfb68e 100%);
  border: 1px solid rgba(31, 35, 38, 0.16);
}

.slip-left {
  left: 22px;
  transform: rotate(-10deg);
}

.slip-center {
  left: 41px;
  height: 82px;
  transform: rotate(2deg);
}

.slip-right {
  right: 22px;
  transform: rotate(11deg);
}

.slips-rattle .slip-left {
  animation: slipRattle 0.24s ease-in-out infinite alternate;
}

.slips-rattle .slip-right {
  animation: slipRattle 0.24s ease-in-out 0.1s infinite alternate;
}

/* Hero Emerging Slip */
.hero-slip {
  position: absolute;
  bottom: 12px;
  left: 50%;
  transform: translateX(-50%) translateY(10px);
  width: 30px;
  height: 112px;
  border-radius: 4px 4px 2px 2px;
  background: linear-gradient(180deg, #fcfbf8 0%, #efe6d5 100%);
  border: 1.5px solid #b5853b;
  box-shadow: 0 6px 18px rgba(31, 35, 38, 0.18);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 8px;
  gap: 6px;
  opacity: 0;
  z-index: 3;
  transition: transform 0.65s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.35s ease;
}

.hero-slip.slip-emerge {
  opacity: 1;
  transform: translateX(-50%) translateY(-68px);
}

.hero-slip-seal {
  font-family: var(--font-serif-ink);
  font-size: 9px;
  line-height: 1;
  padding: 2px 3px;
  border: 1px solid var(--brand-seal, #b8433e);
  color: var(--brand-seal, #b8433e);
  border-radius: 2px;
}

.hero-slip-text {
  writing-mode: vertical-rl;
  text-orientation: upright;
  font-family: var(--font-serif-ink);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.12em;
  color: var(--text-primary, #1f2326);
}

/* Celadon Bamboo Cylinder Body */
.cylinder-body {
  position: absolute;
  top: 13px;
  left: 50%;
  transform: translateX(-50%);
  width: 124px;
  height: 170px;
  border-radius: 6px 6px 26px 26px;
  background: linear-gradient(90deg, #3c584f 0%, #4f7267 28%, #5e8478 46%, #3f5d53 82%, #2f463e 100%);
  border: 1px solid rgba(31, 35, 38, 0.2);
  box-shadow:
    inset 0 10px 14px rgba(255, 255, 255, 0.08),
    inset 0 -10px 18px rgba(0, 0, 0, 0.18),
    0 12px 24px -10px rgba(31, 35, 38, 0.28);
  z-index: 4;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.bamboo-node-line {
  position: absolute;
  left: 6px;
  right: 6px;
  height: 2px;
  background: linear-gradient(90deg, transparent, rgba(239, 234, 224, 0.25), rgba(31, 35, 38, 0.22), transparent);
}

.top-node {
  top: 30px;
}

.bottom-node {
  bottom: 32px;
}

/* Cinnabar Seal Plaque */
.seal-plaque {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  background: #fcfbf8;
  border: 1.5px solid #b5853b;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
  transform: rotate(45deg);
}

.seal-plaque-inner {
  transform: rotate(-45deg);
  font-family: var(--font-serif-ink);
  font-size: 24px;
  font-weight: 700;
  color: var(--brand-seal, #b8433e);
  line-height: 1;
}

.cylinder-front-rim {
  position: absolute;
  top: 6px;
  left: 50%;
  transform: translateX(-50%);
  width: 126px;
  height: 16px;
  border-radius: 50%;
  border-bottom: 2.5px solid #c9a461;
  z-index: 5;
  pointer-events: none;
}

.cylinder-base-rim {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  width: 112px;
  height: 10px;
  border-radius: 50%;
  border-bottom: 2px solid rgba(201, 164, 97, 0.5);
  z-index: 5;
  pointer-events: none;
}

/* Ground Shadow */
.ink-shadow {
  width: 104px;
  height: 14px;
  margin-top: 8px;
  border-radius: 50%;
  background: radial-gradient(ellipse at center, rgba(31, 35, 38, 0.2) 0%, transparent 72%);
  transition: transform 0.3s ease, opacity 0.3s ease;
}

.ink-shadow.shadow-active {
  transform: scaleX(1.18);
  opacity: 0.75;
}

/* Caption */
.stage-caption {
  margin-top: 0.75rem;
  text-align: center;
}

.caption-cta {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.45rem 1.1rem;
  border-radius: 9999px;
  background: var(--bg-subtle, #efeae0);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  font-family: var(--font-serif-ink);
  font-size: 0.8125rem;
  letter-spacing: 0.12em;
  color: var(--text-primary, #1f2326);
}

.caption-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-seal, #b8433e);
}

.caption-status {
  font-family: var(--font-serif-ink);
  font-size: 0.875rem;
  letter-spacing: 0.12em;
  color: var(--text-secondary, #4a5056);
}

.caption-status.is-highlight {
  color: var(--brand-seal, #b8433e);
  font-weight: 600;
}

.stage-error {
  margin-top: 0.75rem;
  padding: 0.5rem 0.9rem;
  border-radius: 10px;
  background: rgba(184, 67, 62, 0.08);
  border: 1px solid rgba(184, 67, 62, 0.22);
  color: var(--brand-seal, #b8433e);
  font-size: 0.75rem;
}

/* Result & Claimed Slip Card */
.slip-card {
  width: 100%;
  max-width: 440px;
  background: var(--bg-canvas, #f6f3ec);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14));
  border-radius: 14px;
  padding: 1.25rem 1.25rem 1.35rem;
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.slip-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.slip-card-seal {
  font-size: 11px;
  padding: 3px 7px;
}

.slip-stars {
  display: flex;
  gap: 4px;
}

.slip-star {
  font-size: 13px;
  color: rgba(31, 35, 38, 0.18);
}

.slip-star.filled {
  color: var(--brand-gold, #b5853b);
}

.slip-title {
  font-family: var(--font-serif-ink);
  font-size: 1.35rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  color: var(--text-primary, #1f2326);
  text-align: center;
  margin: 0;
}

.slip-quote {
  margin: 0;
  padding: 0.85rem 1rem;
  background: var(--bg-surface, #fcfbf8);
  border-left: 3px solid var(--brand-seal, #b8433e);
  border-radius: 0 10px 10px 0;
  font-family: var(--font-serif-ink);
  font-size: 0.9rem;
  line-height: 1.75;
  color: var(--text-secondary, #4a5056);
}

.yiji-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.65rem;
}

.yiji-col {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  border-radius: 10px;
  padding: 0.7rem 0.75rem;
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.yiji-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  border-radius: 5px;
  font-family: var(--font-serif-ink);
  font-size: 12px;
  font-weight: 600;
}

.yi-badge {
  background: rgba(79, 114, 103, 0.12);
  color: var(--brand-celadon, #4f7267);
  border: 1px solid rgba(79, 114, 103, 0.3);
}

.ji-badge {
  background: rgba(184, 67, 62, 0.1);
  color: var(--brand-seal, #b8433e);
  border: 1px solid rgba(184, 67, 62, 0.28);
}

.yiji-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  font-size: 0.8rem;
  color: var(--text-secondary, #4a5056);
}

.claim-btn {
  width: 100%;
  padding: 0.75rem 1.25rem;
  border-radius: 10px;
  border: none;
  background: var(--brand-seal, #b8433e);
  color: #fcfbf8;
  font-family: var(--font-serif-ink);
  font-size: 0.875rem;
  letter-spacing: 0.1em;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.claim-btn:hover {
  background: var(--brand-seal-hover, #9c3530);
}

.claimed-tag {
  font-family: var(--font-serif-ink);
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 4px;
  background: rgba(79, 114, 103, 0.12);
  color: var(--brand-celadon, #4f7267);
  border: 1px solid rgba(79, 114, 103, 0.25);
}

.claimed-coins {
  font-size: 0.75rem;
  color: var(--brand-gold, #b5853b);
  font-weight: 500;
}

.claimed-footnote {
  margin: 0;
  text-align: center;
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  letter-spacing: 0.08em;
}

/* Transitions & Keyframes */
.ink-fade-enter-active,
.ink-fade-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.ink-fade-enter-from {
  opacity: 0;
  transform: translateY(8px);
}

.ink-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@keyframes ritualFloat {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

@keyframes ritualSway {
  0%, 100% {
    transform: rotate(0deg) translateY(0);
  }
  25% {
    transform: rotate(-7deg) translateY(-3px);
  }
  75% {
    transform: rotate(7deg) translateY(-2px);
  }
}

@keyframes slipRattle {
  from {
    transform: translateY(0) rotate(-10deg);
  }
  to {
    transform: translateY(-5px) rotate(-7deg);
  }
}
</style>
