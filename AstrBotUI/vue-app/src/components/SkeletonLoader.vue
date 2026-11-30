<template>
  <div class="animate-pulse">
    <!-- Card Skeleton -->
    <div v-if="type === 'card'" class="bg-gray-200 rounded-3xl" :style="{ height: height || '200px' }">
      <div class="p-6 space-y-4">
        <div class="h-4 bg-gray-300 rounded w-3/4"></div>
        <div class="h-3 bg-gray-300 rounded w-1/2"></div>
        <div class="h-3 bg-gray-300 rounded w-5/6"></div>
      </div>
    </div>

    <!-- Text Skeleton -->
    <div v-else-if="type === 'text'" class="space-y-2">
      <div v-for="i in lines" :key="i" class="h-3 bg-gray-200 rounded" :class="i === lines ? 'w-3/4' : 'w-full'"></div>
    </div>

    <!-- Avatar Skeleton -->
    <div v-else-if="type === 'avatar'" class="bg-gray-200 rounded-full" :style="{ width: size || '48px', height: size || '48px' }"></div>

    <!-- Button Skeleton -->
    <div v-else-if="type === 'button'" class="bg-gray-200 rounded-2xl" :style="{ height: height || '48px', width: width || '100%' }"></div>

    <!-- Tool Grid Skeleton -->
    <div v-else-if="type === 'tool-grid'" class="grid grid-cols-1 gap-4">
      <div v-for="i in count" :key="i" class="bg-gray-200 rounded-[30px] p-5 flex items-center gap-4">
        <div class="w-12 h-12 bg-gray-300 rounded-2xl"></div>
        <div class="flex-1 space-y-2">
          <div class="h-4 bg-gray-300 rounded w-3/4"></div>
          <div class="h-3 bg-gray-300 rounded w-1/2"></div>
        </div>
      </div>
    </div>

    <!-- Custom Skeleton -->
    <div v-else class="bg-gray-200 rounded" :style="{ height: height || '100px', width: width || '100%' }"></div>
  </div>
</template>

<script setup lang="ts">
interface Props {
  type?: 'card' | 'text' | 'avatar' | 'button' | 'tool-grid' | 'custom'
  height?: string
  width?: string
  size?: string
  lines?: number
  count?: number
}

withDefaults(defineProps<Props>(), {
  type: 'custom',
  lines: 3,
  count: 4
})
</script>

<style scoped>
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}
</style>
