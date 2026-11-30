<template>
  <div ref="containerRef" class="tarot-fan-wrapper">
    <!-- UI Layer -->
    <div class="ui-layer">
      <button class="shuffle-btn" @click="startShuffleSequence" title="重新洗牌">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path>
          <path d="M3 3v5h5"></path>
        </svg>
      </button>
    </div>
    
    <!-- Card Slots - 卡槽区域 -->
    <div class="card-slots-container" :class="{ 'many-slots': (maxCards || 5) > 5 }">
      <div 
        v-for="i in (maxCards || 5)" 
        :key="i" 
        class="card-slot"
        :class="{ filled: state.selectedCards.length >= i }"
      >
        <div class="slot-number">{{ i }}</div>
        <div v-if="slotLabels && slotLabels[i - 1]" class="slot-label">{{ slotLabels[i - 1] }}</div>
      </div>
    </div>
    
    <!-- Table Area - 已抽取的牌 -->
    <div ref="tableAreaRef" class="table-area"></div>
    
    <!-- Fan Container - 扇形牌堆 -->
    <div ref="fanContainerRef" class="fan-container"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { fetchTarotCards, type TarotCard } from '@/services/aetheriaTarotService'

const props = defineProps<{
  enabled: boolean
  maxCards?: number
  slotLabels?: string[]
}>()

const emit = defineEmits<{
  (e: 'cardsSelected', cards: TarotCard[]): void
}>()

// DOM 引用
const fanContainerRef = ref<HTMLElement | null>(null)
const tableAreaRef = ref<HTMLElement | null>(null)

// 配置 - 完全复刻原始参数
const CONFIG = {
  cardCount: 78,
  fanRadius: 550,
  fanYOffset: 550,
  tiltAngle: 60,
  friction: 0.95,
  dragSpeed: 0.15,
  clickThreshold: 5,
  dealSpeed: 1.2,  // 发牌速度：每帧发牌数量（降低速度）
  deckX: window.innerWidth / 2,   // 牌堆X位置（屏幕中心）
  deckY: window.innerHeight / 2   // 牌堆Y位置（屏幕中心）
}

// 状态
interface CardState {
  element: HTMLElement
  data: TarotCard
  active: boolean
  visualIndex: number
  reversed: boolean  // 逆位状态
}

const state = ref({
  cards: [] as CardState[],
  fanAngle: 0,
  velocity: 0,
  isDragging: false,
  lastX: 0,
  startX: 0,
  expansion: 1,
  shufflePhase: null as 'dealing' | 'collecting' | null,
  dealCount: 0,
  selectedCards: [] as TarotCard[]
})

let animationId: number | null = null

// 安全随机数
function secureRandom(): number {
  const array = new Uint32Array(1)
  window.crypto.getRandomValues(array)
  return array[0] / 4294967295
}

// Fisher-Yates 洗牌
function fisherYatesShuffle<T>(array: T[]): T[] {
  const arr = [...array]
  let m = arr.length
  while (m) {
    const i = Math.floor(secureRandom() * m--)
    ;[arr[m], arr[i]] = [arr[i], arr[m]]
  }
  return arr
}

// 初始化牌组
async function initDeck() {
  if (!fanContainerRef.value || !tableAreaRef.value) return

  fanContainerRef.value.innerHTML = ''
  tableAreaRef.value.innerHTML = ''

  let deckData = await fetchTarotCards()
  deckData = fisherYatesShuffle(deckData)

  // 设置牌堆位置在屏幕正中心
  const centerX = window.innerWidth / 2
  const centerY = window.innerHeight / 2
  CONFIG.deckX = centerX
  CONFIG.deckY = centerY

  state.value.cards = deckData.map((data, index) => {
    const cardEl = document.createElement('div')
    cardEl.className = 'card'
    
    // 50% 概率逆位
    const isReversed = secureRandom() < 0.5
    if (isReversed) {
      cardEl.classList.add('reversed')
    }
    
    // 初始位置在牌堆（屏幕中心），可见
    const offsetX = window.innerWidth < 768 ? 50 : 70
    const offsetY = window.innerWidth < 768 ? 80 : 110
    const stackOffset = index * 0.5  // 牌堆中的偏移，形成厚度效果
    
    cardEl.style.transform = `translate3d(${centerX - offsetX}px, ${centerY - offsetY + stackOffset}px, 0) rotateX(0deg) rotateZ(0deg)`
    cardEl.style.opacity = '1'  // 初始可见
    cardEl.style.transition = 'none'
    cardEl.style.display = 'block'

    const inner = document.createElement('div')
    inner.className = 'card-inner'

    const back = document.createElement('div')
    back.className = 'card-face card-back'

    const front = document.createElement('div')
    front.className = 'card-face card-front'

    const art = document.createElement('div')
    art.className = 'card-art'

    if (data.image) {
      const img = document.createElement('img')
      img.src = data.image
      img.alt = data.name
      art.appendChild(img)
    } else {
      const suitIcon = data.suit === 'Cups' ? '🏆' :
                       data.suit === 'Wands' ? '🪄' :
                       data.suit === 'Swords' ? '⚔️' : '🪙'
      art.innerText = data.type === 'Major' ? '🔮' : suitIcon
      art.style.fontSize = '3rem'
    }

    const label = document.createElement('div')
    label.className = 'card-label'
    label.innerText = data.name

    front.appendChild(art)
    front.appendChild(label)
    inner.appendChild(back)
    inner.appendChild(front)
    cardEl.appendChild(inner)
    fanContainerRef.value?.appendChild(cardEl)

    cardEl.dataset.index = index.toString()

    return {
      element: cardEl,
      data: data,
      active: true,
      visualIndex: index,
      reversed: cardEl.classList.contains('reversed')
    }
  })

  state.value.fanAngle = 0
  state.value.velocity = 0
  state.value.shufflePhase = 'dealing'
  state.value.dealCount = 0
  state.value.selectedCards = []
}

// 洗牌序列
function startShuffleSequence() {
  if (state.value.shufflePhase) return
  
  // 先收牌
  state.value.shufflePhase = 'collecting'

  // 收回所有已抽出的牌
  state.value.cards.forEach(card => {
    if (!card.active) {
      card.active = true
      if (fanContainerRef.value && card.element.parentNode !== fanContainerRef.value) {
        fanContainerRef.value.appendChild(card.element)
      }
      card.element.classList.remove('flipped', 'active')
    }
    
    // 收牌动画：所有牌飞回屏幕中心
    const centerX = window.innerWidth / 2
    const centerY = window.innerHeight / 2
    const offsetX = window.innerWidth < 768 ? 50 : 70
    const offsetY = window.innerWidth < 768 ? 80 : 110
    
    card.element.style.transition = 'all 0.8s cubic-bezier(0.4, 0, 0.2, 1)'
    card.element.style.transform = `translate3d(${centerX - offsetX}px, ${centerY - offsetY}px, 0) rotateX(0deg) rotateZ(0deg)`
    card.element.style.opacity = '1'  // 收牌时保持可见
  })

  if (tableAreaRef.value) {
    tableAreaRef.value.innerHTML = ''
  }

  // 等待收牌动画完成后重新发牌
  setTimeout(() => {
    initDeck()
  }, 900)
}

// 拖拽开始
function handleStart(x: number) {
  if (state.value.shufflePhase) return
  state.value.isDragging = true
  state.value.lastX = x
  state.value.startX = x
  state.value.velocity = 0
}

// 拖拽移动
function handleMove(x: number) {
  if (!state.value.isDragging || state.value.shufflePhase) return
  const delta = x - state.value.lastX
  state.value.lastX = x
  state.value.fanAngle += delta * CONFIG.dragSpeed
}

// 拖拽结束
function handleEnd() {
  state.value.isDragging = false
}

// 抽牌
function drawCard(originalIndex: number) {
  const cardObj = state.value.cards[originalIndex]
  if (!cardObj || !cardObj.active) return

  const maxCards = props.maxCards || 3
  if (state.value.selectedCards.length >= maxCards) return

  cardObj.element.classList.add('active')
  cardObj.active = false

  // 记录当前是第几张被选中的牌（从0开始）
  const slotIndex = state.value.selectedCards.length

  const rect = cardObj.element.getBoundingClientRect()
  cardObj.element.style.position = 'fixed'
  cardObj.element.style.left = rect.left + 'px'
  cardObj.element.style.top = rect.top + 'px'
  cardObj.element.style.transform = 'scale(1) rotateX(0deg) rotateZ(0deg)'
  cardObj.element.style.zIndex = '2500'
  cardObj.element.style.transition = 'all 0.8s cubic-bezier(0.2, 0.8, 0.2, 1)'

  document.body.appendChild(cardObj.element)
  cardObj.element.offsetHeight // 强制重排

  // 查找对应的卡槽元素
  const slots = document.querySelectorAll('.card-slot')
  const targetSlot = slots[slotIndex] as HTMLElement
  
  if (targetSlot) {
    const targetRect = targetSlot.getBoundingClientRect()
    // 计算卡槽中心位置
    const targetCenterX = targetRect.left + targetRect.width / 2
    const targetCenterY = targetRect.top + targetRect.height / 2
    
    // 计算牌的中心偏移
    const cardWidth = window.innerWidth < 768 ? 100 : 140
    const cardHeight = window.innerWidth < 768 ? 160 : 220
    
    cardObj.element.style.left = (targetCenterX - cardWidth / 2) + 'px'
    cardObj.element.style.top = (targetCenterY - cardHeight / 2) + 'px'
    cardObj.element.classList.add('flipped')
  }

  // 更新视觉索引
  state.value.cards.forEach((c, i) => {
    if (i > originalIndex && c.active) {
      c.visualIndex -= 1
    }
  })

  // 记录已选卡牌（包含逆位信息）
  const selectedCard = {
    ...cardObj.data,
    isReversed: cardObj.reversed
  }
  state.value.selectedCards.push(selectedCard as TarotCard)

  // 当选够牌后触发事件
  if (state.value.selectedCards.length >= maxCards) {
    setTimeout(() => {
      emit('cardsSelected', state.value.selectedCards)
    }, 1000)
  }
}

// 点击处理
function handleClick(e: MouseEvent) {
  if (state.value.shufflePhase) return
  if (Math.abs(e.clientX - state.value.startX) > CONFIG.clickThreshold) return

  const cardEl = (e.target as HTMLElement).closest('.card') as HTMLElement
  if (!cardEl) return

  const index = parseInt(cardEl.dataset.index || '')
  if (!isNaN(index) && state.value.cards[index]?.active) {
    drawCard(index)
  }
}

// 主动画循环 - 发牌动画版本
function update() {
  const centerX = window.innerWidth / 2
  const anchorY = window.innerHeight + CONFIG.fanYOffset
  const offsetX = window.innerWidth < 768 ? 50 : 70
  const offsetY = window.innerWidth < 768 ? 80 : 110

  // 发牌动画阶段
  if (state.value.shufflePhase === 'dealing') {
    state.value.dealCount += CONFIG.dealSpeed  // 每帧发牌数量
    
    state.value.cards.forEach((card, index) => {
      if (!card.active) return
      
      // 计算目标位置（扇形位置）
      const baseAngle = card.visualIndex * (360 / 78)
      let normalizedAngle = baseAngle % 360
      if (normalizedAngle > 180) normalizedAngle -= 360
      if (normalizedAngle < -180) normalizedAngle += 360
      
      const angleRad = normalizedAngle * (Math.PI / 180)
      const targetX = centerX + Math.sin(angleRad) * CONFIG.fanRadius
      const targetY = anchorY - Math.cos(angleRad) * CONFIG.fanRadius
      const targetRot = normalizedAngle
      const targetZIndex = 1000 + Math.floor(normalizedAngle)
      
      if (index < state.value.dealCount) {
        // 已经发出的牌 - 从牌堆飞向扇形位置
        card.element.style.transition = 'all 0.8s cubic-bezier(0.34, 1.56, 0.64, 1)'
        card.element.style.transform = `
          translate3d(${targetX - offsetX}px, ${targetY - offsetY}px, 0) 
          rotateX(${CONFIG.tiltAngle}deg) 
          rotateZ(${targetRot}deg)
        `
        card.element.style.zIndex = targetZIndex.toString()
        card.element.style.opacity = '1'
        card.element.style.display = 'block'
      } else {
        // 还未发出的牌 - 保持在牌堆位置，可见
        const stackOffset = index * 0.5
        card.element.style.transition = 'none'
        card.element.style.transform = `translate3d(${CONFIG.deckX - offsetX}px, ${CONFIG.deckY - offsetY + stackOffset}px, 0) rotateX(0deg) rotateZ(0deg)`
        card.element.style.opacity = '1'  // 保持可见
        card.element.style.display = 'block'
        card.element.style.zIndex = (1000 + index).toString()
      }
    })
    
    // 发牌完成
    if (state.value.dealCount >= 78) {
      state.value.dealCount = 78
      state.value.shufflePhase = null
    }
  }
  // 收牌动画阶段（由CSS transition处理，这里不需要额外逻辑）
  else if (state.value.shufflePhase === 'collecting') {
    // 等待CSS动画完成
  }
  // 正常交互状态
  else if (!state.value.shufflePhase) {
    // 惯性滑动
    if (!state.value.isDragging) {
      state.value.fanAngle += state.value.velocity
      state.value.velocity *= CONFIG.friction
      if (Math.abs(state.value.velocity) < 0.001) state.value.velocity = 0
    }
    
    const totalActive = state.value.cards.filter(c => c.active).length
    const baseStep = 360 / (totalActive > 0 ? totalActive : 1)
    const angleStep = baseStep
    
    state.value.cards.forEach((card) => {
      if (!card.active) return
      
      const baseAngle = state.value.fanAngle + (card.visualIndex * angleStep)
      let normalizedAngle = baseAngle % 360
      if (normalizedAngle > 180) normalizedAngle -= 360
      if (normalizedAngle < -180) normalizedAngle += 360
      
      const angleRad = normalizedAngle * (Math.PI / 180)
      const targetX = centerX + Math.sin(angleRad) * CONFIG.fanRadius
      const targetY = anchorY - Math.cos(angleRad) * CONFIG.fanRadius
      const targetRot = normalizedAngle
      const targetZIndex = 1000 + Math.floor(normalizedAngle)
      
      // 隐藏视野外的牌
      if (Math.abs(normalizedAngle) > 100) {
        card.element.style.display = 'none'
        return
      } else {
        card.element.style.display = 'block'
        card.element.style.opacity = '1'
      }
      
      card.element.style.transform = `
        translate3d(${targetX - offsetX}px, ${targetY - offsetY}px, 0) 
        rotateX(${CONFIG.tiltAngle}deg) 
        rotateZ(${targetRot}deg)
      `
      card.element.style.zIndex = targetZIndex.toString()
    })
  }

  animationId = requestAnimationFrame(update)
}

// 设置事件监听
function setupEvents() {
  // 全局鼠标事件
  const onMouseDown = (e: MouseEvent) => {
    if (state.value.shufflePhase) return
    if ((e.target as HTMLElement).closest('.card') || e.clientY > window.innerHeight * 0.5) {
      handleStart(e.clientX)
    }
  }

  const onMouseMove = (e: MouseEvent) => {
    if (state.value.isDragging) {
      handleMove(e.clientX)
      state.value.velocity = (e.movementX || 0) * CONFIG.dragSpeed
    }
  }

  const onMouseUp = () => handleEnd()

  // 全局触摸事件
  const onTouchStart = (e: TouchEvent) => {
    if (state.value.shufflePhase) return
    if ((e.target as HTMLElement).closest('.card') || e.touches[0].clientY > window.innerHeight * 0.5) {
      handleStart(e.touches[0].clientX)
    }
  }

  const onTouchMove = (e: TouchEvent) => {
    if (state.value.isDragging) {
      const touch = e.touches[0]
      const movementX = touch.clientX - state.value.lastX
      handleMove(touch.clientX)
      state.value.velocity = movementX * CONFIG.dragSpeed
    }
  }

  const onTouchEnd = () => handleEnd()

  const onClick = (e: MouseEvent) => handleClick(e)

  const onResize = () => {
    if (window.innerWidth < 768) {
      CONFIG.fanRadius = 300
      CONFIG.fanYOffset = 300
      CONFIG.tiltAngle = 55
    } else {
      CONFIG.fanRadius = 550
      CONFIG.fanYOffset = 550
      CONFIG.tiltAngle = 60
    }
    // 更新牌堆位置到屏幕中心
    CONFIG.deckX = window.innerWidth / 2
    CONFIG.deckY = window.innerHeight / 2
  }

  // 初始化响应式配置
  onResize()

  window.addEventListener('mousedown', onMouseDown)
  window.addEventListener('mousemove', onMouseMove)
  window.addEventListener('mouseup', onMouseUp)
  window.addEventListener('touchstart', onTouchStart, { passive: true })
  window.addEventListener('touchmove', onTouchMove, { passive: false })
  window.addEventListener('touchend', onTouchEnd)
  window.addEventListener('click', onClick)
  window.addEventListener('resize', onResize)

  // 返回清理函数
  return () => {
    window.removeEventListener('mousedown', onMouseDown)
    window.removeEventListener('mousemove', onMouseMove)
    window.removeEventListener('mouseup', onMouseUp)
    window.removeEventListener('touchstart', onTouchStart)
    window.removeEventListener('touchmove', onTouchMove)
    window.removeEventListener('touchend', onTouchEnd)
    window.removeEventListener('click', onClick)
    window.removeEventListener('resize', onResize)
  }
}

let cleanupEvents: (() => void) | null = null

// 监听 enabled 属性
watch(() => props.enabled, (newVal) => {
  if (newVal && !animationId) {
    initDeck()
    update()
    cleanupEvents = setupEvents()
  }
}, { immediate: true })

onMounted(() => {
  if (props.enabled) {
    initDeck()
    update()
    cleanupEvents = setupEvents()
  }
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  if (cleanupEvents) {
    cleanupEvents()
  }
  // 清理移到 body 的卡牌元素
  state.value.cards.forEach(card => {
    if (card.element.parentNode === document.body) {
      card.element.remove()
    }
  })
})

defineExpose({
  shuffleDeck: startShuffleSequence,
  getSelectedCards: () => state.value.selectedCards
})
</script>

<style scoped>
/* 完全复刻原始样式 */
.tarot-fan-wrapper {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: #0f172a;
  background-image: radial-gradient(circle at 50% 0%, #334155, #020617 90%);
  color: #e2e8f0;
  font-family: 'Cinzel', serif;
  overflow: hidden;
  user-select: none;
  -webkit-user-select: none;
}

.ui-layer {
  position: absolute;
  bottom: 40px;
  right: 40px;
  z-index: 3000;
  pointer-events: auto;
}

.shuffle-btn {
  background: rgba(15, 23, 42, 0.9);
  border: 1px solid #fbbf24;
  color: #fbbf24;
  width: 48px;
  height: 48px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.3s ease;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.5);
  pointer-events: auto;
}

.shuffle-btn:hover {
  background: #fbbf24;
  color: #0f172a;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.6);
  transform: translateY(-2px);
}

.card-slots-container {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  gap: 1.5rem;
  z-index: 2400;
  pointer-events: none;
}

/* 多卡槽布局 (>5张) */
.card-slots-container.many-slots {
  flex-wrap: wrap;
  justify-content: center;
  max-width: 680px;
  gap: 0.75rem;
  transform: translate(-50%, -55%);
}

/* 单个卡槽 */
.card-slot {
  width: 120px;
  height: 180px;
  border: 3px dashed rgba(251, 191, 36, 0.4);
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.3);
  backdrop-filter: blur(5px);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  transition: all 0.3s ease;
  box-shadow: 0 0 20px rgba(251, 191, 36, 0.1);
}

.card-slot::before {
  content: '';
  position: absolute;
  inset: 8px;
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 8px;
  pointer-events: none;
}

/* 已填充的卡槽 */
.card-slot.filled {
  border-style: solid;
  border-color: rgba(251, 191, 36, 0.8);
  background: rgba(251, 191, 36, 0.1);
  box-shadow: 0 0 30px rgba(251, 191, 36, 0.3);
}

/* 卡槽编号 */
.slot-number {
  font-size: 3rem;
  color: rgba(251, 191, 36, 0.3);
  font-weight: bold;
  font-family: 'Cinzel', serif;
  transition: all 0.3s ease;
}

.card-slot.filled .slot-number {
  color: rgba(251, 191, 36, 0.6);
  transform: scale(0.8);
}

/* 卡槽位置名称 */
.slot-label {
  font-size: 0.6rem;
  color: rgba(251, 191, 36, 0.5);
  font-family: 'KaiTi', serif;
  margin-top: 2px;
  white-space: nowrap;
}

.card-slot.filled .slot-label {
  color: rgba(251, 191, 36, 0.8);
}

/* 多卡槽时缩小尺寸 */
.many-slots .card-slot {
  width: 90px;
  height: 135px;
}

.many-slots .slot-number {
  font-size: 1.8rem;
}

@media (max-width: 768px) {
  .card-slots-container {
    gap: 0.75rem;
  }
  
  .card-slot {
    width: 80px;
    height: 120px;
  }
  
  .slot-number {
    font-size: 2rem;
  }

  .many-slots .card-slot {
    width: 55px;
    height: 85px;
  }

  .many-slots .slot-number {
    font-size: 1.2rem;
  }

  .many-slots .slot-label {
    font-size: 0.5rem;
  }

  .card-slots-container.many-slots {
    max-width: 380px;
    gap: 0.4rem;
  }
}

.table-area {
  flex: 1;
  position: absolute;
  top: 0;
  width: 100%;
  display: none;  /* 隐藏 table-area，不在此处显示已选的牌 */
  justify-content: center;
  align-items: center;
  flex-wrap: wrap;
  padding: 20px;
  box-sizing: border-box;
  perspective: 1000px;
  z-index: 10;
  pointer-events: none;
}

.fan-container {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  touch-action: none;
  z-index: 20;
  perspective: 1000px;
  perspective-origin: 50% 30%;
  pointer-events: none;
}
</style>

<style>
/* 全局卡牌样式 - 不使用 scoped 以便应用到动态创建的元素 */
:root {
  --card-width: 100px;
  --card-height: 160px;
  --card-radius: 8px;
  --accent-gold: #fbbf24;
  --bg-color: #0f172a;
}

@media (min-width: 768px) {
  :root {
    --card-width: 140px;
    --card-height: 220px;
  }
}

.card {
  position: absolute;
  width: var(--card-width);
  height: var(--card-height);
  border-radius: var(--card-radius);
  transform-style: preserve-3d;
  will-change: transform;
  box-shadow: -8px 0 15px rgba(0,0,0,0.5);
  pointer-events: auto;
  cursor: grab;
}

.card:active {
  cursor: grabbing;
}

.card-inner {
  position: relative;
  width: 100%;
  height: 100%;
  text-align: center;
  transition: transform 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
  transform-style: preserve-3d;
  border-radius: var(--card-radius);
}

.card.flipped .card-inner {
  transform: rotateY(180deg);
}

.card-face {
  position: absolute;
  width: 100%;
  height: 100%;
  -webkit-backface-visibility: hidden;
  backface-visibility: hidden;
  border-radius: var(--card-radius);
  display: flex;
  justify-content: center;
  align-items: center;
  box-sizing: border-box;
  border: 1px solid rgba(255,255,255,0.1);
}

.card-back {
  background-color: #1e1b4b;
  background-image: url('/background.png');
  background-size: 145% 145%;
  background-position: center;
  background-repeat: no-repeat;
  box-shadow: inset 0 0 20px rgba(0,0,0,0.8);
  border: 1px solid #7c3aed;
  overflow: hidden;
}

.card-back::after {
  content: '';
  position: absolute;
  top: 6px;
  left: 6px;
  right: 6px;
  bottom: 6px;
  border: 2px double rgba(251, 191, 36, 0.4);
  border-radius: 4px;
}

/* 逆位牌样式 - 翻开后图片倒置 */
.card.reversed.flipped .card-front {
  transform: rotateY(180deg) rotateZ(180deg);
}

.card-front {
  background: #fffbeb;
  color: #451a03;
  transform: rotateY(180deg);
  border: 3px double var(--accent-gold);
  font-weight: bold;
  font-size: 1.1rem;
  flex-direction: column;
  padding: 0;
  box-shadow: inset 0 0 20px rgba(0,0,0,0.1);
  gap: 0;
  position: relative;
}

.card-art {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255,255,255,0.4);
  overflow: hidden;
  position: absolute;
  top: 0;
  left: 0;
}

.card-art img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  object-position: center;
}

.card-label {
  width: 100%;
  font-size: 0.75em;
  text-align: center;
  line-height: 1.3;
  padding: 8px 6px;
  background: rgba(255, 251, 235, 0.98);
  backdrop-filter: blur(4px);
  position: absolute;
  bottom: 0;
  left: 0;
  z-index: 10;
  word-wrap: break-word;
  overflow-wrap: break-word;
  border-top: 1px solid rgba(69, 26, 3, 0.2);
  box-sizing: border-box;
  min-height: 2.5em;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Cinzel', serif;
}

/* 逆位牌的文字标签也需要旋转回来保持可读 */
.card.reversed.flipped .card-label {
  transform: rotateZ(180deg);
}

.card.active .card-back {
  border-color: #fbbf24;
  filter: brightness(1.4);
  box-shadow: 0 0 25px rgba(251, 191, 36, 0.5);
}

.table-slot {
  width: var(--card-width);
  height: var(--card-height);
  margin: 10px;
  pointer-events: auto;
}
</style>
