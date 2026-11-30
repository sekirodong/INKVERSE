<template>
  <div class="relative h-full w-full flex items-center justify-center">
    
    <!-- 3D Bamboo Cylinder -->
    <div class="relative w-48 md:w-64 lg:w-72 h-[120%] -mb-20 lg:-mb-32 transform -rotate-2 group transition-transform duration-700 hover:rotate-0 pointer-events-none select-none">
      
      <!-- The Glow Base -->
      <div class="absolute bottom-[10%] left-1/2 -translate-x-1/2 w-64 h-32 bg-emerald-300/30 blur-[60px] rounded-full pointer-events-none" />

      <!-- Bamboo Body - Multi-layered Gradients for 3D Jade Effect -->
      <div class="w-full h-full rounded-[40px] overflow-hidden shadow-[0_20px_50px_rgba(20,50,30,0.15)] relative border-l border-white/20 border-r border-emerald-900/10">
        <!-- Base Color -->
        <div class="absolute inset-0 bg-gradient-to-r from-emerald-800 via-emerald-600 to-emerald-800" />
        <!-- Specular Highlight (Shininess) -->
        <div class="absolute inset-0 bg-gradient-to-r from-transparent via-white/20 to-transparent w-full opacity-60 blur-sm" style="transform: translateX(-30%)" />
        <!-- Texture/Grain -->
        <div class="absolute inset-0 opacity-10 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')]" />
        
        <!-- Bamboo Segments (Horizontal Lines) -->
        <div class="absolute top-[20%] w-full h-1 bg-emerald-900/20 blur-[1px] shadow-sm" />
        <div class="absolute top-[45%] w-full h-1 bg-emerald-900/20 blur-[1px] shadow-sm" />
        <div class="absolute top-[70%] w-full h-1 bg-emerald-900/20 blur-[1px] shadow-sm" />
      </div>

      <!-- Ink Momo (Panda) Peeking from top right -->
      <div class="absolute top-[18%] -right-12 w-28 h-28 z-10 animate-bounce-slow" style="animation-duration: 3s">
        <!-- Ink-style Panda Illustration using SVG -->
        <svg viewBox="0 0 100 100" class="drop-shadow-lg">
          <path d="M30,50 Q20,30 50,20 Q80,30 70,50 Q80,80 50,85 Q20,80 30,50" fill="white" stroke="#222" stroke-width="2" stroke-linejoin="round" />
          <path d="M25,35 Q15,25 25,15 Q35,25 25,35" fill="#222" /> <!-- Left Ear -->
          <path d="M75,35 Q85,25 75,15 Q65,25 75,35" fill="#222" /> <!-- Right Ear -->
          <path d="M35,45 Q30,55 40,58 Q45,50 35,45" fill="#222" opacity="0.9" /> <!-- Left Eye -->
          <path d="M65,45 Q70,55 60,58 Q55,50 65,45" fill="#222" opacity="0.9" /> <!-- Right Eye -->
          <circle cx="50" cy="62" r="3" fill="#222" /> <!-- Nose -->
        </svg>
      </div>

      <!-- Vertical Text Label -->
      <div class="absolute top-1/4 -left-16 writing-vertical text-emerald-800/60 font-serif text-2xl tracking-[0.5em] font-bold pointer-events-auto cursor-default hover:text-emerald-900 transition-colors">
        每日一签
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// 纯装饰组件，不包含抽签功能
</script>

<style scoped>
/* Writing mode for vertical text */
.writing-vertical {
  writing-mode: vertical-rl;
  text-orientation: upright;
}

/* Bounce animation for panda */
@keyframes bounce-slow {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.animate-bounce-slow {
  animation: bounce-slow 3s ease-in-out infinite;
}
</style>
