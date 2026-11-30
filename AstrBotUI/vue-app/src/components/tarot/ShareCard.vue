<template>
  <div class="share-card-container" ref="cardRef">
    <!-- 分享卡片主体 -->
    <div class="share-card" :class="cardTheme">
      <!-- 背景装饰 -->
      <div class="card-bg">
        <div class="bg-pattern"></div>
        <div class="bg-glow"></div>
      </div>

      <!-- 头部 -->
      <div class="card-header">
        <div class="logo">
          <span class="logo-icon">🔮</span>
          <span class="logo-text">墨见浮生</span>
        </div>
        <div class="date">{{ formattedDate }}</div>
      </div>

      <!-- 塔罗牌展示 -->
      <div class="tarot-display">
        <div class="card-frame" :class="{ reversed: isReversed }">
          <img v-if="cardImage" :src="cardImage" :alt="cardName" class="card-image" />
          <div v-else class="card-placeholder">🌙</div>
        </div>
        <div class="card-info">
          <h2 class="card-name">{{ cardName }}</h2>
          <span class="card-orientation">{{ isReversed ? '逆位' : '正位' }}</span>
        </div>
      </div>

      <!-- 关键词 -->
      <div class="keyword-section">
        <div class="keyword-label">今日关键词</div>
        <div class="keyword-value">{{ keyword }}</div>
      </div>

      <!-- 寄语 -->
      <div class="message-section">
        <p class="message-text">{{ message }}</p>
      </div>

      <!-- 底部 -->
      <div class="card-footer">
        <div class="footer-decoration">✦ ✦ ✦</div>
        <p class="footer-text">愿星辰指引你的道路</p>
      </div>
    </div>

    <!-- 操作按钮 -->
    <div class="share-actions" v-if="showActions">
      <button class="action-btn save-btn" @click="saveAsImage">
        <span class="btn-icon">📥</span>
        保存图片
      </button>
      <button class="action-btn share-btn" @click="shareCard">
        <span class="btn-icon">🔗</span>
        分享
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

// Props
const props = defineProps<{
  cardName: string
  cardImage?: string
  isReversed?: boolean
  keyword: string
  message: string
  date?: string
  theme?: 'mystical' | 'light' | 'dark'
  showActions?: boolean
}>()

// Emits
const emit = defineEmits<{
  (e: 'save'): void
  (e: 'share'): void
}>()

// Refs
const cardRef = ref<HTMLElement | null>(null)

// Computed
const cardTheme = computed(() => props.theme || 'mystical')

const formattedDate = computed(() => {
  if (props.date) return props.date
  const now = new Date()
  const year = now.getFullYear()
  const month = now.getMonth() + 1
  const day = now.getDate()
  return `${year}年${month}月${day}日`
})

// 加载 html2canvas（动态导入，避免增加 bundle 大小）
async function loadHtml2Canvas(): Promise<any> {
  return new Promise((resolve, reject) => {
    if ((window as any).html2canvas) {
      resolve((window as any).html2canvas)
      return
    }
    const script = document.createElement('script')
    script.src = 'https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js'
    script.onload = () => resolve((window as any).html2canvas)
    script.onerror = reject
    document.head.appendChild(script)
  })
}

// 生成分享卡片 Canvas
async function generateCanvas(): Promise<HTMLCanvasElement | null> {
  if (!cardRef.value) return null
  const card = cardRef.value.querySelector('.share-card') as HTMLElement
  if (!card) return null

  try {
    const html2canvas = await loadHtml2Canvas()
    const canvas = await html2canvas(card, {
      useCORS: true,
      scale: 2,        // 高分辨率
      backgroundColor: null,
      logging: false
    })
    return canvas
  } catch (err) {
    console.error('生成图片失败:', err)
    return null
  }
}

// 保存为图片
async function saveAsImage() {
  const canvas = await generateCanvas()
  if (!canvas) {
    alert('图片生成失败，请尝试截图保存')
    return
  }

  const link = document.createElement('a')
  link.download = `塔罗-${props.cardName}-${formattedDate.value}.png`
  link.href = canvas.toDataURL('image/png')
  link.click()
  emit('save')
}

// 分享卡片
async function shareCard() {
  const canvas = await generateCanvas()

  if (canvas && navigator.share) {
    try {
      // 尝试分享图片文件
      canvas.toBlob(async (blob) => {
        if (!blob) return
        const file = new File([blob], `tarot-${props.cardName}.png`, { type: 'image/png' })
        const shareData: ShareData = {
          title: `今日塔罗 - ${props.cardName}`,
          text: `【${props.keyword}】${props.message}`,
          files: [file]
        }
        if (navigator.canShare && navigator.canShare(shareData)) {
          await navigator.share(shareData)
        } else {
          // 降级为纯文字分享
          await navigator.share({
            title: `今日塔罗 - ${props.cardName}`,
            text: `【${props.keyword}】${props.message}`,
            url: window.location.href
          })
        }
        emit('share')
      }, 'image/png')
      return
    } catch (err) {
      if ((err as Error).name !== 'AbortError') {
        console.error('分享失败:', err)
      }
    }
  }

  // 降级：下载图片或复制到剪贴板
  if (canvas) {
    const link = document.createElement('a')
    link.download = `塔罗-${props.cardName}-${formattedDate.value}.png`
    link.href = canvas.toDataURL('image/png')
    link.click()
  } else {
    try {
      await navigator.clipboard.writeText(`今日塔罗 - ${props.cardName}\n【${props.keyword}】${props.message}`)
      alert('已复制到剪贴板')
    } catch {
      alert('分享失败，请尝试截图')
    }
  }
  emit('share')
}
</script>

<style scoped>
.share-card-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
  padding: 20px;
}

.share-card {
  position: relative;
  width: 320px;
  padding: 24px;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4);
}

/* 神秘主题 */
.share-card.mystical {
  background: linear-gradient(135deg, #1a0f2e 0%, #2d1b4e 50%, #1a0f2e 100%);
  color: #fef3c7;
}

.share-card.mystical .card-bg {
  background: radial-gradient(circle at 30% 20%, rgba(251, 191, 36, 0.1), transparent 50%);
}

/* 浅色主题 */
.share-card.light {
  background: linear-gradient(135deg, #fef7ed 0%, #fff7e6 100%);
  color: #1a0f2e;
}

/* 深色主题 */
.share-card.dark {
  background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%);
  color: #e2e8f0;
}

/* 背景装饰 */
.card-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.bg-pattern {
  position: absolute;
  inset: 0;
  opacity: 0.05;
  background-image: 
    radial-gradient(circle at 20% 30%, #fbbf24 1px, transparent 1px),
    radial-gradient(circle at 80% 70%, #fbbf24 1px, transparent 1px);
  background-size: 40px 40px;
}

.bg-glow {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(251, 191, 36, 0.1), transparent 40%);
}

/* 头部 */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  position: relative;
  z-index: 1;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
}

.logo-icon {
  font-size: 1.5rem;
}

.logo-text {
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0.1em;
}

.date {
  font-size: 0.75rem;
  opacity: 0.7;
}

/* 塔罗牌展示 */
.tarot-display {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 20px;
  position: relative;
  z-index: 1;
}

.card-frame {
  width: 140px;
  height: 210px;
  border: 3px solid rgba(251, 191, 36, 0.5);
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
  transition: transform 0.3s ease;
}

.card-frame.reversed {
  transform: rotate(180deg);
}

.card-image {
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
  font-size: 4rem;
  background: linear-gradient(135deg, #2d1b4e, #1a0f2e);
}

.card-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
}

.card-name {
  font-size: 1.3rem;
  font-weight: 600;
  margin: 0;
}

.card-orientation {
  font-size: 0.85rem;
  padding: 4px 12px;
  background: rgba(251, 191, 36, 0.2);
  border-radius: 20px;
  color: #fbbf24;
}

/* 关键词 */
.keyword-section {
  text-align: center;
  margin-bottom: 16px;
  position: relative;
  z-index: 1;
}

.keyword-label {
  font-size: 0.75rem;
  opacity: 0.6;
  margin-bottom: 6px;
}

.keyword-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: #fbbf24;
  text-shadow: 0 0 20px rgba(251, 191, 36, 0.5);
}

/* 寄语 */
.message-section {
  text-align: center;
  padding: 16px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  margin-bottom: 20px;
  position: relative;
  z-index: 1;
}

.message-text {
  font-size: 0.95rem;
  line-height: 1.7;
  margin: 0;
  font-style: italic;
}

/* 底部 */
.card-footer {
  text-align: center;
  position: relative;
  z-index: 1;
}

.footer-decoration {
  color: rgba(251, 191, 36, 0.5);
  letter-spacing: 0.5em;
  margin-bottom: 8px;
}

.footer-text {
  font-size: 0.75rem;
  opacity: 0.5;
  margin: 0;
}

/* 操作按钮 */
.share-actions {
  display: flex;
  gap: 16px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border: none;
  border-radius: 25px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.save-btn {
  background: linear-gradient(135deg, #fbbf24, #f59e0b);
  color: #1a0f2e;
}

.share-btn {
  background: rgba(251, 191, 36, 0.2);
  color: #fbbf24;
  border: 1px solid rgba(251, 191, 36, 0.5);
}

.action-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
}

.btn-icon {
  font-size: 1.1rem;
}
</style>
