<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'

const props = defineProps<{
  size?: 'sm' | 'md' | 'lg'
  interactive?: boolean
}>()

const sizeMap = {
  sm: { container: 'w-24 h-32', img: 'w-20 h-24' },
  md: { container: 'w-40 h-52', img: 'w-36 h-44' },
  lg: { container: 'w-56 h-72', img: 'w-48 h-60' }
}

const currentSize = computed(() => sizeMap[props.size || 'md'])

// State
const isBlinking = ref(false)
const isClicked = ref(false)
const bubbleText = ref('')
const showBubbleState = ref(false)

let blinkTimer: number | null = null
let bubbleTimer: number | null = null

// Blink system - random interval (2-5s)
const startBlinking = () => {
  if (!props.interactive) return

  const scheduleNextBlink = () => {
    const nextBlink = Math.random() * 3000 + 2000

    blinkTimer = window.setTimeout(() => {
      isBlinking.value = true
      
      setTimeout(() => {
        isBlinking.value = false
      }, 250)

      // Occasionally double blink
      if (Math.random() > 0.8) {
        setTimeout(() => {
          isBlinking.value = true
          setTimeout(() => {
            isBlinking.value = false
          }, 250)
        }, 300)
      }

      scheduleNextBlink()
    }, nextBlink)
  }

  scheduleNextBlink()
}

// Click handler
const handleClick = () => {
  if (!props.interactive) return

  // Jelly animation
  isClicked.value = true
  setTimeout(() => {
    isClicked.value = false
  }, 500)

  // Show bubble
  const texts = ["客官有何吩咐？", "再戳我就晕啦~", "今日运势不错哦", "墨水要洒出来啦！"]
  const randomText = texts[Math.floor(Math.random() * texts.length)]
  
  bubbleText.value = randomText
  showBubbleState.value = true

  if (bubbleTimer) clearTimeout(bubbleTimer)
  bubbleTimer = window.setTimeout(() => {
    showBubbleState.value = false
  }, 2500)

  // Startle blink
  isBlinking.value = true
  setTimeout(() => {
    isBlinking.value = false
  }, 250)
}

onMounted(() => {
  startBlinking()
})

onUnmounted(() => {
  if (blinkTimer) clearTimeout(blinkTimer)
  if (bubbleTimer) clearTimeout(bubbleTimer)
})
</script>

<template>
  <div 
    :class="['relative flex flex-col items-center justify-center cursor-pointer select-none', currentSize.container]"
    @click="handleClick"
  >
    <!-- Speech Bubble -->
    <Transition name="bubble">
      <div
        v-if="interactive && showBubbleState"
        class="absolute -top-6 left-1/2 -translate-x-1/2 bg-[#fffdf5] px-3 py-2 rounded-lg border border-[#d4c4b7] text-xs text-[#5e2f0d] whitespace-nowrap pointer-events-none shadow-lg z-20"
        style="font-family: KaiTi, serif"
      >
        {{ bubbleText }}
      </div>
    </Transition>

    <!-- Mascot container with breathing animation -->
    <div
      :class="[
        'relative transition-transform duration-100',
        currentSize.img,
        isClicked ? 'animate-poke' : ''
      ]"
      :style="{
        animation: isClicked ? 'none' : 'organic-breathe 4s ease-in-out infinite'
      }"
    >
      <!-- Eyelids for blinking -->
      <div
        v-if="interactive"
        class="eyelids absolute flex justify-between pointer-events-none z-10"
        :style="{
          top: '48%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: '32px',
          height: '16px'
        }"
      >
        <div
          :class="['eyelid w-[20px] h-full bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'animate-blink' : '']"
          :style="{
            transformOrigin: 'top',
            transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
          }"
        />
        <div
          :class="['eyelid w-[20px] h-full bg-[#2b2b2b] rounded-full opacity-90', isBlinking ? 'animate-blink' : '']"
          :style="{
            transformOrigin: 'top',
            transform: isBlinking ? 'scaleY(1)' : 'scaleY(0)'
          }"
        />
      </div>

      <!-- Mascot Image -->
      <img 
        src="/images/mascot/ink-mascot.png" 
        class="w-full h-full object-contain"
        alt="Mascot"
        style="filter: drop-shadow(0 8px 16px rgba(0,0,0,0.15));"
      />
    </div>

    <!-- Ground Shadow -->
    <div
      class="absolute bottom-0 w-16 h-4 -z-10"
      style="
        background: radial-gradient(rgba(50, 30, 10, 0.25), transparent 70%);
        animation: shadow-breathe 4s ease-in-out infinite;
      "
    />
  </div>
</template>

<style scoped>
@keyframes organic-breathe {
  0%, 100% {
    transform: translateY(0) scale(1, 1);
  }
  50% {
    transform: translateY(-5px) scale(1.02, 0.98);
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
  30% { transform: scale(1.15, 0.88); }
  50% { transform: scale(0.92, 1.08); }
  100% { transform: scale(1, 1); }
}

.animate-poke {
  animation: jelly-poke 0.5s;
}

@keyframes shadow-breathe {
  0%, 100% {
    transform: scale(1);
    opacity: 0.25;
  }
  50% {
    transform: scale(0.85);
    opacity: 0.12;
  }
}

/* Bubble animation */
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
</style>
