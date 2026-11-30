<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'

export interface Message {
  id: string
  text: string
  sender: 'user' | 'spirit'
  timestamp: number
}

interface Props {
  id: number
  messages: Message[]
  zIndex: number
  isFlipped: boolean
  isActive: boolean
  typingText?: string
  canFlipForward: boolean
  isFilled: boolean
}

const props = defineProps<Props>()
const emit = defineEmits<{
  flip: [side: 'left' | 'right']
}>()

const rotation = ref(0)
const scrollContainer = ref<HTMLDivElement | null>(null)
const isFlipping = ref(false)

watch(() => props.isFlipped, (flipped, oldFlipped) => {
  rotation.value = flipped ? -180 : 0
  
  // 翻页时设置翻页状态
  if (flipped !== oldFlipped) {
    isFlipping.value = true
    setTimeout(() => {
      isFlipping.value = false
    }, 1200) // 与动画时长一致
  }
})

// 当有新消息时，滚动到底部
watch(() => props.messages.length, async () => {
  await nextTick()
  if (scrollContainer.value && props.isActive) {
    scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
  }
})

const handleFlip = (side: 'left' | 'right') => {
  emit('flip', side)
}
</script>

<template>
  <div 
    class="absolute inset-0 w-full h-full origin-left transition-transform duration-[1200ms] ease-[cubic-bezier(0.645,0.045,0.355,1)]"
    :style="{ 
      zIndex: zIndex,
      transform: `rotateY(${rotation}deg)`,
      transformStyle: 'flat',
      pointerEvents: 'auto'
    }"
  >
    <!-- 正面 (内容) -->
    <div 
      :class="[
        'absolute inset-0 w-full h-full bg-[#fffcf5] rounded-r-md shadow-sm backface-hidden transition-all duration-300',
        !isFlipped && canFlipForward ? 'group' : ''
      ]"
      style="overflow: hidden; display: flex; flex-direction: column;"
    >
      <!-- 纸张纹理 -->
      <div class="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cream-paper.png')] opacity-30 pointer-events-none mix-blend-multiply" />
      
      <!-- 横线效果 -->
      <div 
        class="absolute inset-0 pointer-events-none opacity-10"
        style="background-image: linear-gradient(#999 1px, transparent 1px); background-size: 100% 2.5rem; margin-top: 4rem;"
      />

      <!-- 翻页时的阴影 - 增强效果 -->
      <div 
        class="absolute inset-0 bg-gradient-to-r from-transparent via-black/10 to-black/30 pointer-events-none transition-opacity duration-1000"
        :style="{ opacity: isFlipped ? 1 : 0 }"
      />
      
      <!-- 翻页动画时的额外高光效果 -->
      <div 
        v-if="isFlipping"
        class="absolute inset-0 bg-gradient-to-r from-white/0 via-white/30 to-white/0 pointer-events-none animate-page-shine"
      />

      <!-- 翻页边缘高亮 -->
      <div 
        v-if="!isFlipped && canFlipForward"
        class="absolute top-0 right-0 bottom-0 w-12 bg-gradient-to-l from-black/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer z-10" 
        @click="handleFlip('right')"
      />

      <!-- 内容区域 - 使用绝对定位和固定高度 -->
      <div 
        ref="scrollContainer"
        class="relative font-handwriting text-xl md:text-2xl leading-loose text-gray-700 space-y-6 custom-scrollbar pl-4 pr-8 py-10 md:px-12 md:py-16"
        style="flex: 1; overflow-y: auto; overflow-x: hidden; min-height: 0; transform: translateZ(0); will-change: scroll-position; -webkit-overflow-scrolling: touch; overscroll-behavior: contain;"
      >
        <div 
          v-for="msg in messages" 
          :key="msg.id" 
          :class="['relative pl-8 flex-shrink-0', msg.sender === 'spirit' ? 'text-[#6d5c6a]' : 'text-[#3e5066] font-medium']"
        >
          <span class="absolute left-0 top-1 text-lg opacity-60">
            {{ msg.sender === 'spirit' ? '🔮' : '✨' }}
          </span>
          <p class="whitespace-pre-wrap">{{ msg.text }}</p>
        </div>
        
        <!-- 打字中 -->
        <div v-if="isActive && typingText" class="relative pl-8 text-[#6d5c6a] flex-shrink-0">
          <span class="absolute left-0 top-1 text-lg opacity-60">🔮</span>
          <p class="whitespace-pre-wrap">{{ typingText }}<span class="animate-pulse">|</span></p>
        </div>
        
        <!-- 导航按钮区域 -->
        <div class="mt-auto flex justify-between items-center pt-4 flex-shrink-0">
          <!-- 上一页按钮 -->
          <button 
            v-if="isActive && id > 0"
            @click.stop="handleFlip('left')"
            class="flex items-center gap-2 px-6 py-2 bg-white/50 border border-[#d4af37]/40 text-[#d4af37] text-sm md:text-base tracking-widest uppercase rounded-full hover:bg-[#d4af37] hover:text-white transition-all duration-300 shadow-sm font-sans italic"
          >
            <span class="text-xl">←</span> 上一页
          </button>
          <div v-else></div>
          
          <!-- 下一页按钮 -->
          <button 
            v-if="isActive && isFilled && !isFlipped"
            @click.stop="handleFlip('right')"
            class="flex items-center gap-2 px-6 py-2 bg-white/50 border border-[#d4af37]/40 text-[#d4af37] text-sm md:text-base tracking-widest uppercase rounded-full hover:bg-[#d4af37] hover:text-white transition-all duration-300 shadow-sm font-sans italic"
          >
            下一页 <span class="text-xl">→</span>
          </button>
        </div>
      </div>
    </div>

    <!-- 背面 -->
    <div 
      @click="isFlipped && handleFlip('left')"
      :class="[
        'absolute inset-0 w-full h-full bg-[#f4f1ea] rounded-l-md rotate-y-180 backface-hidden shadow-md cursor-default transition-all duration-300',
        isFlipped ? 'hover:bg-[#eeebe3] cursor-pointer group' : ''
      ]"
    >
      <div class="absolute inset-0 bg-gradient-to-l from-black/5 to-transparent pointer-events-none" />
      
      <!-- 返回翻页边缘 -->
      <div 
        v-if="isFlipped"
        class="absolute top-0 left-0 bottom-0 w-12 bg-gradient-to-r from-black/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" 
      />

      <!-- 背面提示 -->
      <div class="absolute inset-0 flex items-center justify-center opacity-5 pointer-events-none">
        <span class="text-5xl italic font-serif">灵魂日记</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.preserve-3d {
  transform-style: preserve-3d;
}

.backface-hidden {
  backface-visibility: hidden;
}

.rotate-y-180 {
  transform: rotateY(-180deg);
}

.font-handwriting {
  font-family: 'Zen Kaku Gothic New', 'KaiTi', serif;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #e5e5e5;
  border-radius: 4px;
}

/* 翻页高光动画 */
@keyframes page-shine {
  0% {
    transform: translateX(-100%) skewX(-15deg);
    opacity: 0;
  }
  50% {
    opacity: 1;
  }
  100% {
    transform: translateX(200%) skewX(-15deg);
    opacity: 0;
  }
}

.animate-page-shine {
  animation: page-shine 1.2s ease-out;
}
</style>
