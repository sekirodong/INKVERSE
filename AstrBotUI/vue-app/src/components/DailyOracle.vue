<script setup lang="ts">
import { ref } from 'vue'
import { Loader2 } from 'lucide-vue-next'
import InkBall from './InkBall.vue'
import type { FortuneResult } from '../types'

const loading = ref(false)
const fortune = ref<FortuneResult | null>(null)

const handleDrawStick = async () => {
  loading.value = true
  // 模拟API调用
  await new Promise(resolve => setTimeout(resolve, 1500))
  fortune.value = {
    score: 85,
    keyword: '大吉',
    description: '今日运势极佳，适合开展新计划。贵人运旺盛，有望获得意外之喜。保持积极心态，好运自然来。',
    yi: ['签约', '出行', '会友'],
    ji: ['争执', '熬夜', '冲动消费']
  }
  loading.value = false
}

const resetFortune = () => {
  fortune.value = null
}
</script>

<template>
  <div class="flex flex-col items-center py-8">
    <div v-if="!fortune" class="relative cursor-pointer group" @click="handleDrawStick">
      <div v-if="loading" class="flex flex-col items-center gap-4">
        <Loader2 class="animate-spin text-rouge" :size="48" />
        <p class="text-gray-500 font-ink text-xl">缘起墨开，正在问卜...</p>
      </div>
      <div v-else class="flex flex-col items-center gap-6">
        <div class="relative">
          <div class="w-24 h-40 border-4 border-ink rounded-t-full relative flex items-end pb-4 bg-white overflow-hidden shadow-inner">
            <div 
              v-for="i in 8" 
              :key="i"
              class="w-2 h-32 bg-rouge mx-0.5 rounded-full opacity-80 animate-stick"
              :style="{ animationDelay: `${i * 0.2}s` }"
            />
          </div>
          <div class="absolute -bottom-4 left-1/2 -translate-x-1/2 w-32 h-8 bg-ink rounded-full" />
        </div>
        <p class="text-xl font-ink bg-rouge text-white px-6 py-2 rounded-full shadow-lg group-hover:scale-110 transition-transform">
          点击摇签
        </p>
      </div>
    </div>

    <Transition name="fade">
      <div 
        v-if="fortune"
        class="w-full max-w-md bg-white p-8 rounded-[40px] shadow-2xl relative border-2 border-rouge"
      >
        <button 
          @click="resetFortune"
          class="absolute top-4 right-4 text-gray-400 hover:text-gray-600"
        >✕</button>
        <div class="flex items-center gap-4 mb-6">
          <InkBall size="sm" />
          <div>
            <h3 class="text-2xl font-bold font-ink">{{ fortune.keyword }}</h3>
            <div class="flex gap-1">
              <div 
                v-for="i in 5" 
                :key="i" 
                :class="['w-3 h-3 rounded-full', i <= fortune.score / 20 ? 'bg-gamboge' : 'bg-gray-200']"
              />
            </div>
          </div>
        </div>
        
        <p class="text-gray-700 leading-relaxed mb-6 bg-slate-50 p-4 rounded-xl border-l-4 border-bamboo">
          {{ fortune.description }}
        </p>

        <div class="grid grid-cols-2 gap-4 text-sm">
          <div class="bg-bamboo/10 p-3 rounded-lg border border-bamboo/20">
            <span class="text-bamboo font-bold block mb-1">宜</span>
            <div v-for="(item, idx) in fortune.yi" :key="idx" class="text-gray-600">• {{ item }}</div>
          </div>
          <div class="bg-rouge/10 p-3 rounded-lg border border-rouge/20">
            <span class="text-rouge font-bold block mb-1">忌</span>
            <div v-for="(item, idx) in fortune.ji" :key="idx" class="text-gray-600">• {{ item }}</div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
@keyframes stick {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}
.animate-stick {
  animation: stick 2s ease-in-out infinite;
}
.fade-enter-active, .fade-leave-active {
  transition: all 0.3s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
  transform: scale(0.8) translateY(50px);
}
</style>
