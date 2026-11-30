<template>
  <div class="fixed bottom-2 right-2 text-xs text-gray-400 font-mono bg-white/50 backdrop-blur-sm px-2 py-1 rounded">
    v{{ version }} | {{ buildTime }}
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

// 版本号和构建时间将在构建时注入
const version = ref(import.meta.env.VITE_APP_VERSION || '1.0.0')
const buildTime = ref(import.meta.env.VITE_BUILD_TIME || new Date().toISOString().slice(0, 16).replace('T', ' '))
</script>
