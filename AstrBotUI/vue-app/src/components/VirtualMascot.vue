<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useToast } from '../composables/useToast'

const router = useRouter()
const authStore = useAuthStore()
const { showError } = useToast()

interface Props {
  size?: 'small' | 'medium' | 'large'
  position?: 'fixed' | 'relative'
  enableInteraction?: boolean
  showBubble?: boolean
  eyelidTop?: string // 眼皮垂直位置
  eyelidLeft?: string // 眼皮水平位置
  eyelidWidth?: string // 眼皮容器宽度
  eyelidHeight?: string // 眼皮高度
  eyelidGap?: string // 眼皮间距
  singleEyelidWidth?: string // 单个眼皮宽度
}

const props = withDefaults(defineProps<Props>(), {
  size: 'medium',
  position: 'fixed',
  enableInteraction: true,
  showBubble: true,
  eyelidTop: '48%', // 默认位置（适用于登录、注册、移动端等）
  eyelidLeft: '50%', // 默认水平居中
  eyelidWidth: '62px', // 默认容器宽度
  eyelidHeight: '22px', // 默认眼皮高度
  eyelidGap: '0px', // 默认间距
  singleEyelidWidth: '32px' // 默认单个眼皮宽度
})

// State
const isBlinking = ref(false)
const isHovered = ref(false)
const rotation = ref({ x: 0, y: 0 })
const isPressed = ref(false)
const bubbleText = ref('')
const showBubbleState = ref(false)

const containerRef = ref<HTMLDivElement | null>(null)
let blinkTimer: number | null = null
let bubbleTimer: number | null = null
let longPressTimer: number | null = null
const LONG_PRESS_DURATION = 500 // 长按触发时间（毫秒）

// Size configurations
const sizeConfig = {
  small: { width: '140px', height: '150px' },
  medium: { width: '180px', height: '195px' },
  large: { width: '240px', height: '260px' }
}

const currentSize = computed(() => sizeConfig[props.size])

// 眨眼系统 - 随机间隔触发眨眼动画（2-5秒）
const startBlinking = () => {
  if (!props.enableInteraction) return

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

// 鼠标跟随 - 监听mousemove事件，计算3D旋转角度
const handleMouseMove = (e: MouseEvent) => {
  if (!props.enableInteraction || !containerRef.value) return

  const rect = containerRef.value.getBoundingClientRect()
  const centerX = rect.left + rect.width / 2
  const centerY = rect.top + rect.height / 2

  const offsetX = e.clientX - centerX
  const offsetY = e.clientY - centerY

  // 计算旋转角度（限制最大角度）
  const rotateY = (offsetX / window.innerWidth) * 40 // 左右转
  const rotateX = -(offsetY / window.innerHeight) * 30 // 上下抬头低头

  rotation.value = { x: rotateX, y: rotateY }
}

const handleMouseLeave = () => {
  rotation.value = { x: 0, y: 0 }
  isHovered.value = false
}

// 长按开始 - 启动长按计时器
const handleTouchStart = (e: MouseEvent | TouchEvent) => {
  if (!props.enableInteraction) return
  
  isPressed.value = true
  
  longPressTimer = window.setTimeout(() => {
    // 认证检查 - 未登录用户不能直接进入心灵探索
    if (!authStore.isAuthenticated) {
      showError('请先登录后再开启灵魂探索~')
      router.push({ name: 'Login' })
      return
    }
    // 长按触发 - 导航到灵魂调色师
    console.log('[VirtualMascot] Long press detected, navigating to SoulColorist')
    router.push({ name: 'SoulColorist' })
  }, LONG_PRESS_DURATION)
}

// 长按结束 - 清除计时器
const handleTouchEnd = () => {
  isPressed.value = false
  
  if (longPressTimer) {
    clearTimeout(longPressTimer)
    longPressTimer = null
  }
}

// 点击反馈 - 点击时触发眨眼动画和悬浮效果
const handleClick = () => {
  if (!props.enableInteraction) return
  
  // 如果是长按触发的，不执行点击逻辑
  if (isPressed.value) {
    return
  }

  console.log('[VirtualMascot] Click - Setting isHovered to true')
  
  // 点击时设置悬浮状态
  isHovered.value = true

  // 点击时眨眼
  isBlinking.value = true
  setTimeout(() => {
    isBlinking.value = false
  }, 250)

  // 显示气泡
  if (props.showBubble) {
    const texts = ["客官有何吩咐？", "再戳我就晕啦~", "长按墨墨可以探索心灵喔~", "今日运势不错哦", "墨水要洒出来啦！"]
    const randomText = texts[Math.floor(Math.random() * texts.length)]
    
    bubbleText.value = randomText
    showBubbleState.value = true

    if (bubbleTimer) clearTimeout(bubbleTimer)
    bubbleTimer = window.setTimeout(() => {
      showBubbleState.value = false
    }, 2500)
  }
}

// 鼠标进入 - 悬浮效果
const handleMouseEnter = () => {
  if (!props.enableInteraction) return
  console.log('[VirtualMascot] Mouse Enter - Setting isHovered to true')
  isHovered.value = true
  console.log('[VirtualMascot] isHovered.value is now:', isHovered.value)
}

// 鼠标离开 - 回归正常
const handleMouseLeaveContainer = () => {
  if (!props.enableInteraction) return
  console.log('[VirtualMascot] Mouse Leave - Setting isHovered to false')
  isHovered.value = false
  rotation.value = { x: 0, y: 0 }
}

onMounted(() => {
  startBlinking()
  
  if (props.enableInteraction) {
    document.addEventListener('mousemove', handleMouseMove)
    document.addEventListener('mouseleave', handleMouseLeave)
  }
})

onUnmounted(() => {
  if (blinkTimer) clearTimeout(blinkTimer)
  if (bubbleTimer) clearTimeout(bubbleTimer)
  if (longPressTimer) clearTimeout(longPressTimer)
  
  document.removeEventListener('mousemove', handleMouseMove)
  document.removeEventListener('mouseleave', handleMouseLeave)
})
</script>

<template>
  <div
    ref="containerRef"
    :class="[
      'mascot-container cursor-pointer select-none z-[9999]',
      position === 'fixed' ? 'fixed bottom-8 right-8' : 'relative'
    ]"
    :style="{
      width: currentSize.width,
      height: currentSize.height,
      perspective: '800px'
    }"
    @click="handleClick"
    @mouseover="handleMouseEnter"
    @mouseout="handleMouseLeaveContainer"
    @mousedown="handleTouchStart"
    @mouseup="handleTouchEnd"
    @touchstart.passive="handleTouchStart"
    @touchend="handleTouchEnd"
    @touchcancel="handleTouchEnd"
  >
    <!-- 气泡 -->
    <Transition name="bubble">
      <div
        v-if="showBubble && showBubbleState"
        class="absolute -top-5 left-1/2 -translate-x-1/2 bg-[#fffdf5] px-3 py-2 rounded-lg border border-[#d4c4b7] text-xs text-[#5e2f0d] whitespace-nowrap pointer-events-none shadow-lg"
        style="font-family: KaiTi, serif"
      >
        {{ bubbleText }}
      </div>
    </Transition>

    <!-- 3D倾斜层 -->
    <div
      :class="[
        'mascot-tilt-layer relative w-full h-full transition-transform duration-100 ease-out',
        { 'is-hovered': isHovered }
      ]"
      :style="{
        transformStyle: 'preserve-3d',
        transform: isHovered 
          ? `rotateY(${rotation.y}deg) rotateX(${rotation.x}deg) translateY(-12px) scale(1.08)`
          : `rotateY(${rotation.y}deg) rotateX(${rotation.x}deg)`
      }"
    >
      <!-- 呼吸层 -->
      <div
        class="mascot-breathe-layer relative w-full h-full transition-all duration-300 ease-out"
      >
        <!-- 眼皮系统 -->
        <div
          v-if="enableInteraction"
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
            :class="['eyelid bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'animate-blink' : '']"
            :style="{
              width: props.singleEyelidWidth,
              height: '100%',
              transformOrigin: 'top',
              transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
            }"
            data-testid="eyelid"
          />
          <div
            :class="['eyelid bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'animate-blink' : '']"
            :style="{
              width: props.singleEyelidWidth,
              height: '100%',
              transformOrigin: 'top',
              transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
            }"
            data-testid="eyelid"
          />
        </div>

        <!-- 吉祥物图片 -->
        <img
          src="/images/mascot/ink-mascot.png"
          alt="墨团"
          class="mascot-img w-full h-full object-contain"
          style="
            filter: drop-shadow(0 10px 10px rgba(50, 30, 10, 0.2));
            transform-origin: bottom center;
          "
        />
      </div>
    </div>

    <!-- 底部阴影 -->
    <div
      class="shadow absolute bottom-1 left-1/2 -translate-x-1/2 w-20 h-5 -z-10"
      style="
        background: radial-gradient(rgba(50, 30, 10, 0.3), transparent 70%);
        transform: translateX(-50%) rotateX(60deg);
        animation: shadow-breathe 4s ease-in-out infinite;
      "
    />

    <!-- 长按提示 -->
    <Transition name="fade">
      <div
        v-if="showBubble && !showBubbleState && enableInteraction"
        class="absolute -bottom-4 left-1/2 -translate-x-1/2 text-[10px] text-gray-400 whitespace-nowrap pointer-events-none opacity-60"
        style="font-family: KaiTi, serif"
      >
        长按开启灵魂探索~
      </div>
    </Transition>
  </div>
</template>

<style scoped>
@keyframes organic-breathe {
  0%, 100% {
    transform: translateY(0) scale(1, 1);
  }
  50% {
    transform: translateY(-6px) scale(1.02, 0.98);
  }
}

@keyframes blink-anim {
  0% { transform: scaleY(0); }
  50% { transform: scaleY(1); }
  100% { transform: scaleY(0); }
}

.animate-blink {
  animation: blink-anim 0.25s ease-in-out;
}

@keyframes jelly-poke {
  0% { transform: scale(1, 1); }
  30% { transform: scale(1.2, 0.85); }
  50% { transform: scale(0.9, 1.1); }
  100% { transform: scale(1, 1); }
}

.animate-poke {
  animation: jelly-poke 0.5s;
}

@keyframes shadow-breathe {
  0%, 100% {
    transform: translateX(-50%) rotateX(60deg) scale(1);
    opacity: 0.3;
  }
  50% {
    transform: translateX(-50%) rotateX(60deg) scale(0.8);
    opacity: 0.15;
  }
}

/* 气泡动画 */
.bubble-enter-active {
  transition: all 0.3s ease-out;
}

.bubble-leave-active {
  transition: all 0.3s ease-in;
}

.bubble-enter-from {
  opacity: 0;
  transform: translateX(-50%) translateY(10px);
}

.bubble-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-10px);
}

/* 呼吸动画 - 应用到内层 */
.mascot-breathe-layer {
  animation: organic-breathe 4s ease-in-out infinite;
}

/* Vue响应式：悬停时停止呼吸动画 */
.is-hovered .mascot-breathe-layer {
  animation: none !important;
}

/* Vue响应式：悬浮效果 */
.mascot-tilt-layer {
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), 
              filter 0.3s ease-out;
}

.is-hovered {
  filter: drop-shadow(0 18px 25px rgba(50, 30, 10, 0.3)) !important;
}

/* CSS hover fallback - 确保鼠标悬浮时触发悬浮效果 */
.mascot-container:hover .mascot-tilt-layer {
  transform: translateY(-12px) scale(1.08);
  filter: drop-shadow(0 18px 25px rgba(50, 30, 10, 0.3));
}

.mascot-container:hover .mascot-breathe-layer {
  animation: none !important;
}

/* Fade transition for hint text */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.5s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
