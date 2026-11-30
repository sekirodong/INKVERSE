<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'

interface Props {
  size?: 'small' | 'medium' | 'large'
  // 眼皮位置参数 - 独立于 VirtualMascot
  eyelidTop?: string
  eyelidLeft?: string
  eyelidWidth?: string
  eyelidHeight?: string
  eyelidGap?: string
  singleEyelidWidth?: string
}

const props = withDefaults(defineProps<Props>(), {
  size: 'small',
  eyelidTop: '53.7%',
  eyelidLeft: '50.1%',
  eyelidWidth: '46.5px',
  eyelidHeight: '14px',
  eyelidGap: '11px',
  singleEyelidWidth: '66.5px'
})

const router = useRouter()

// State
const isBlinking = ref(false)
const rotation = ref({ x: 0, y: 0 })
const isPressed = ref(false)
const showBubble = ref(false)
const bubbleText = ref('')

const containerRef = ref<HTMLDivElement | null>(null)
let blinkTimer: number | null = null
let longPressTimer: number | null = null
let bubbleTimer: number | null = null

// Size configurations
const sizeConfig = {
  small: { width: '140px', height: '150px' },
  medium: { width: '180px', height: '195px' },
  large: { width: '240px', height: '260px' }
}

const currentSize = computed(() => sizeConfig[props.size])

// 眨眼系统 - 随机间隔触发眨眼动画（2-5秒）
const startBlinking = () => {
  const scheduleNextBlink = () => {
    const nextBlink = Math.random() * 3000 + 2000 // 2-5秒随机间隔

    blinkTimer = window.setTimeout(() => {
      isBlinking.value = true
      
      setTimeout(() => {
        isBlinking.value = false
      }, 250)

      // 偶尔连眨两次（显得更像生物）
      if (Math.random() > 0.8) {
        setTimeout(() => {
          isBlinking.value = true
          setTimeout(() => {
            isBlinking.value = false
          }, 250)
        }, 300)
      }

      scheduleNextBlink() // 循环
    }, nextBlink)
  }

  scheduleNextBlink()
}

// 鼠标跟随 - 计算3D旋转角度
const handleMouseMove = (e: MouseEvent) => {
  if (!containerRef.value) return

  const rect = containerRef.value.getBoundingClientRect()
  const centerX = rect.left + rect.width / 2
  const centerY = rect.top + rect.height / 2

  const offsetX = e.clientX - centerX
  const offsetY = e.clientY - centerY

  const rotateY = (offsetX / window.innerWidth) * 40
  const rotateX = -(offsetY / window.innerHeight) * 30

  rotation.value = { x: rotateX, y: rotateY }
}

const handleMouseLeave = () => {
  rotation.value = { x: 0, y: 0 }
}

// 长按处理
const handleTouchStart = (e: TouchEvent) => {
  e.preventDefault()
  isPressed.value = true
  
  // 设置长按定时器（800ms）
  longPressTimer = window.setTimeout(() => {
    handleLongPress()
  }, 800)
}

const handleTouchEnd = () => {
  isPressed.value = false
  
  // 清除长按定时器
  if (longPressTimer) {
    clearTimeout(longPressTimer)
    longPressTimer = null
  }
}

const handleMouseDown = () => {
  isPressed.value = true
  
  // 设置长按定时器（800ms）
  longPressTimer = window.setTimeout(() => {
    handleLongPress()
  }, 800)
}

const handleMouseUp = () => {
  isPressed.value = false
  
  // 清除长按定时器
  if (longPressTimer) {
    clearTimeout(longPressTimer)
    longPressTimer = null
  }
}

const handleLongPress = () => {
  console.log('长按触发！跳转到灵魂调色师')
  
  // 显示气泡提示
  bubbleText.value = '进入灵魂探讨~'
  showBubble.value = true
  
  // 眨眼反馈
  isBlinking.value = true
  setTimeout(() => {
    isBlinking.value = false
  }, 250)
  
  // 跳转到灵魂调色师（3D书本AI对话）
  router.push('/soul-colorist')
  
  // 2秒后隐藏气泡
  if (bubbleTimer) clearTimeout(bubbleTimer)
  bubbleTimer = window.setTimeout(() => {
    showBubble.value = false
  }, 2000)
}

const handleClick = () => {
  // 普通点击显示随机气泡
  const texts = ['客官有何吩咐？', '再戳我就晕啦~', '今日运势不错哦', '墨水要洒出来啦！', '长按我可以进入灵魂探讨哦~']
  bubbleText.value = texts[Math.floor(Math.random() * texts.length)]
  showBubble.value = true
  
  // 眨眼反馈
  isBlinking.value = true
  setTimeout(() => {
    isBlinking.value = false
  }, 250)
  
  // 2.5秒后隐藏气泡
  if (bubbleTimer) clearTimeout(bubbleTimer)
  bubbleTimer = window.setTimeout(() => {
    showBubble.value = false
  }, 2500)
}

onMounted(() => {
  startBlinking()
  document.addEventListener('mousemove', handleMouseMove)
  document.addEventListener('mouseleave', handleMouseLeave)
})

onUnmounted(() => {
  if (blinkTimer) clearTimeout(blinkTimer)
  if (longPressTimer) clearTimeout(longPressTimer)
  if (bubbleTimer) clearTimeout(bubbleTimer)
  document.removeEventListener('mousemove', handleMouseMove)
  document.removeEventListener('mouseleave', handleMouseLeave)
})
</script>

<template>
  <div
    ref="containerRef"
    class="nav-mascot-container relative cursor-pointer select-none"
    :style="{
      width: currentSize.width,
      height: currentSize.height,
      perspective: '800px'
    }"
    @click="handleClick"
    @mousedown="handleMouseDown"
    @mouseup="handleMouseUp"
    @mouseleave="handleMouseUp"
    @touchstart="handleTouchStart"
    @touchend="handleTouchEnd"
    @touchcancel="handleTouchEnd"
  >
    <!-- 气泡 -->
    <transition name="bubble">
      <div
        v-if="showBubble"
        class="absolute -top-2 left-1/2 -translate-x-1/2 bg-[#fffdf5] px-3 py-2 rounded-lg border border-[#d4c4b7] text-xs text-[#5e2f0d] whitespace-nowrap pointer-events-none shadow-lg z-20"
        style="font-family: 'KaiTi', serif"
      >
        {{ bubbleText }}
        <div class="absolute -bottom-1 left-1/2 -translate-x-1/2 w-2 h-2 bg-[#fffdf5] border-r border-b border-[#d4c4b7] rotate-45"></div>
      </div>
    </transition>

    <!-- 3D倾斜层 -->
    <div
      class="relative w-full h-full transition-transform duration-100 ease-out"
      :style="{
        transformStyle: 'preserve-3d',
        transform: `rotateY(${rotation.y}deg) rotateX(${rotation.x}deg) scale(${isPressed ? 0.95 : 1})`
      }"
    >
      <!-- 呼吸层 -->
      <div class="nav-mascot-breathe relative w-full h-full">
        <!-- 眼皮系统 -->
        <div
          class="eyelids absolute flex pointer-events-none z-10"
          :style="{
            top: props.eyelidTop,
            left: props.eyelidLeft,
            transform: 'translate(-50%, -50%)',
            width: props.eyelidWidth,
            height: props.eyelidHeight,
            justifyContent: 'space-between',
            gap: props.eyelidGap
          }"
        >
          <div
            :class="['eyelid bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'nav-animate-blink' : '']"
            :style="{
              width: props.singleEyelidWidth,
              height: '100%',
              transformOrigin: 'top',
              transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
            }"
          />
          <div
            :class="['eyelid bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'nav-animate-blink' : '']"
            :style="{
              width: props.singleEyelidWidth,
              height: '100%',
              transformOrigin: 'top',
              transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
            }"
          />
        </div>

        <!-- 吉祥物图片 -->
        <img
          src="/images/mascot/ink-mascot.png"
          alt="墨团"
          class="w-full h-full object-contain"
          style="
            filter: drop-shadow(0 10px 10px rgba(50, 30, 10, 0.2));
            transform-origin: bottom center;
          "
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes nav-organic-breathe {
  0%, 100% {
    transform: translateY(0) scale(1, 1);
  }
  50% {
    transform: translateY(-6px) scale(1.02, 0.98);
  }
}

@keyframes nav-blink-anim {
  0% { transform: scaleY(0); }
  50% { transform: scaleY(1); }
  100% { transform: scaleY(0); }
}

.nav-animate-blink {
  animation: nav-blink-anim 0.25s ease-in-out;
}

.nav-mascot-breathe {
  animation: nav-organic-breathe 4s ease-in-out infinite;
}

/* 气泡动画 */
.bubble-enter-active,
.bubble-leave-active {
  transition: all 0.3s ease;
}

.bubble-enter-from {
  opacity: 0;
  transform: translate(-50%, 10px);
}

.bubble-leave-to {
  opacity: 0;
  transform: translate(-50%, -10px);
}

.bubble-enter-to,
.bubble-leave-from {
  opacity: 1;
  transform: translate(-50%, 0);
}
</style>
