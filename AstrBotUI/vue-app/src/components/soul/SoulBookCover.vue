<script setup lang="ts">
interface Props {
  isOpen: boolean
}

const props = defineProps<Props>()
const emit = defineEmits<{
  open: []
}>()

const handleOpen = (e: MouseEvent) => {
  e.preventDefault()
  e.stopPropagation()
  console.log('[SoulBookCover] 开启封印按钮被点击')
  emit('open')
}
</script>

<template>
  <div 
    :class="[
      'absolute inset-0 w-full h-full transition-all duration-1000 ease-[cubic-bezier(0.25,1,0.5,1)] origin-left preserve-3d',
      isOpen ? 'rotate-y-180 pointer-events-none' : ''
    ]"
    :style="{ 
      transform: isOpen ? 'rotateY(-180deg)' : 'translateZ(50px)',
      zIndex: 10000
    }"
  >
    <!-- 封面正面 -->
    <div class="absolute inset-0 w-full h-full bg-leather rounded-r-lg shadow-2xl backface-hidden flex flex-col items-center justify-center border-l-8 border-[#e6dcc3] pointer-events-none">
      <!-- 装饰边框 -->
      <div class="absolute inset-4 border-2 border-[#d4af37] opacity-60 rounded-r-md" />
      <div class="absolute inset-6 border border-[#d4af37] opacity-40 rounded-r-md" />

      <div class="text-center px-8 relative">
        <h1 class="font-serif text-4xl md:text-5xl text-[#d4af37] mb-4 drop-shadow-sm tracking-widest font-bold select-none">
          灵魂云游指南
        </h1>
        <div class="w-16 h-1 bg-[#d4af37] mx-auto mb-6 rounded-full opacity-50" />
        <p class="font-sans text-[#8a8a8a] text-sm md:text-base tracking-widest uppercase mb-8 select-none">
          挖掘你内心深处的秘密
        </p>
        
        <!-- 长按提示 -->
        <p class="font-sans text-[#b8b8b8] text-xs mb-6 select-none animate-pulse">
          💡 提示：长按按钮可开启灵魂探索
        </p>
        
        <!-- 按钮占位符 -->
        <div class="h-[56px]"></div>
      </div>
    </div>

    <!-- 按钮层 - 独立于封面背景 -->
    <div class="absolute inset-0 w-full h-full backface-hidden flex items-center justify-center pointer-events-none">
      <button 
        type="button"
        @click="handleOpen"
        @mousedown.stop
        @touchstart.stop
        class="seal-button group px-10 py-4 bg-white border-2 border-[#d4af37] text-[#d4af37] font-serif rounded-full 
        shadow-[0_8px_20px_rgba(212,175,55,0.3)] hover:shadow-[0_12px_25px_rgba(212,175,55,0.4)] 
        hover:bg-[#fcfbf9] transition-all duration-300 cursor-pointer pointer-events-auto"
        style="margin-top: 180px;"
      >
        <span class="text-xl tracking-[0.3em] font-bold pointer-events-none">开启封印</span>
      </button>
    </div>

    <!-- 封面内侧 -->
    <div class="absolute inset-0 w-full h-full bg-leather rounded-l-lg shadow-inner rotate-y-180 backface-hidden border-r-8 border-[#e6dcc3]">
       <div class="absolute inset-0 bg-black/15" />
       <div class="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cream-paper.png')] opacity-20" />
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

.bg-leather {
  background-color: #fdf6e3;
  background-image: url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100' height='100' filter='url(%23noise)' opacity='0.08'/%3E%3C/svg%3E");
}

/* 确保按钮在 3D 空间中可点击 */
.seal-button {
  position: relative;
  transform: translateZ(300px) !important;
  pointer-events: auto !important;
  z-index: 999999 !important;
  isolation: isolate;
  /* 移除所有可能干扰的样式 */
  backface-visibility: visible !important;
}

/* Hover 时添加放大和发光效果 */
.seal-button:hover {
  transform: translateZ(300px) scale(1.05) !important;
  box-shadow: 
    0 12px 25px rgba(212, 175, 55, 0.4),
    0 0 40px rgba(212, 175, 55, 0.3),
    0 0 60px rgba(212, 175, 55, 0.2);
}

/* 确保按钮文字不阻挡点击 */
.seal-button span {
  pointer-events: none;
}
</style>
