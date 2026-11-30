<script setup lang="ts">
import { computed } from 'vue'

// 生成随机粒子数据
const particles = computed(() => {
  return Array.from({ length: 30 }).map((_, i) => ({
    id: i,
    left: `${Math.random() * 100}%`,
    top: `${Math.random() * 100}%`,
    delay: `${Math.random() * 5}s`,
    duration: `${10 + Math.random() * 20}s`,
    size: `${2 + Math.random() * 4}px`,
  }))
})
</script>

<template>
  <div class="fixed inset-0 w-full h-full -z-10 overflow-hidden pointer-events-none">
    <!-- 动态渐变背景 -->
    <div 
      class="absolute inset-0 bg-gradient-to-br from-[#ffdde1] to-[#ee9ca7]"
      style="animation: pulse 10s ease-in-out infinite;"
    />
    
    <!-- 浮动粒子 -->
    <div
      v-for="p in particles"
      :key="p.id"
      class="absolute rounded-full bg-white opacity-60 blur-[1px]"
      :style="{
        left: p.left,
        top: p.top,
        width: p.size,
        height: p.size,
        animationDelay: p.delay,
        animationDuration: p.duration,
        animation: `float-mote ${p.duration} linear infinite`
      }"
    />
  </div>
</template>

<style scoped>
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.9; }
}

@keyframes float-mote {
  0% { transform: translateY(0px) translateX(0px); opacity: 0; }
  50% { opacity: 0.8; }
  100% { transform: translateY(-100vh) translateX(50px); opacity: 0; }
}
</style>
