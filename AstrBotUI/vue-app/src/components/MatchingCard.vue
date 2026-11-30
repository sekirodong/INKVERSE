<script setup lang="ts">
import { Heart } from 'lucide-vue-next'
import type { UserProfile } from '../types'

defineProps<{
  user: UserProfile
  strength: number
}>()

defineEmits<{
  like: []
  dislike: []
}>()
</script>

<template>
  <div class="bg-white rounded-[50px] overflow-hidden shadow-xl border border-gray-100 flex flex-col h-[600px] w-full max-w-sm mx-auto relative group">
    <div class="relative h-2/3">
      <img :src="user.avatar" class="w-full h-full object-cover" :alt="user.name" />
      <div class="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
      <div class="absolute bottom-6 left-6 text-white">
        <h2 class="text-2xl font-bold font-ink">{{ user.name }}</h2>
        <div class="flex gap-2 mt-1">
          <span class="bg-rouge/80 px-2 py-0.5 rounded text-xs">{{ user.mbti }}</span>
          <span class="bg-bamboo/80 px-2 py-0.5 rounded text-xs">{{ user.zodiac }}</span>
        </div>
      </div>
    </div>

    <div class="flex-1 p-6 flex flex-col items-center justify-between">
      <!-- Red Thread -->
      <div class="w-full relative py-4 flex flex-col items-center">
        <div class="text-xs text-gray-400 mb-2 font-ink">姻缘红线</div>
        <div class="w-full h-1 bg-gray-100 rounded-full relative overflow-hidden">
          <div 
            class="h-full bg-rouge shadow-[0_0_8px_rgba(240,145,153,0.8)] transition-all duration-1000"
            :style="{ width: `${strength}%` }"
          />
        </div>
        <div 
          v-if="strength > 85"
          class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-rouge p-1 rounded-full text-white scale-110 shadow-lg"
        >
          <Heart :size="14" fill="currentColor" />
        </div>
        <div class="mt-2 text-rouge font-bold text-sm">契合度 {{ strength }}%</div>
      </div>

      <p class="text-gray-500 text-sm text-center px-4 italic line-clamp-2">
        "{{ user.bio }}"
      </p>

      <div class="flex justify-center gap-8 w-full">
        <button 
          @click="$emit('dislike')"
          class="w-14 h-14 rounded-full border-2 border-gray-200 flex items-center justify-center text-gray-300 hover:bg-gray-50 transition-colors"
        >✕</button>
        <button 
          @click="$emit('like')"
          class="w-14 h-14 rounded-full bg-rouge text-white flex items-center justify-center shadow-lg hover:scale-110 transition-transform"
        >
          <Heart fill="currentColor" />
        </button>
      </div>
    </div>
  </div>
</template>
