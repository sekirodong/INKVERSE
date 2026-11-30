<template>
  <div class="absolute inset-0 pointer-events-none overflow-hidden z-0">
    <div class="absolute inset-0 bg-gradient-to-b from-pink-100/50 to-rose-50/80" />
    <div
      v-for="petal in petals"
      :key="petal.id"
      class="petal-fall absolute w-4 h-6 bg-pink-300/40 rounded-full blur-[1px]"
      :style="{
        left: petal.left + '%',
        animationDuration: petal.duration + 's',
        animationDelay: petal.delay + 's',
        borderTopLeftRadius: '50%',
        borderBottomRightRadius: '50%',
      }"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

interface Petal {
  id: number
  left: number
  delay: number
  duration: number
}

const petals = ref<Petal[]>([])

onMounted(() => {
  petals.value = Array.from({ length: 15 }).map((_, i) => ({
    id: i,
    left: Math.random() * 100,
    delay: Math.random() * 10,
    duration: 15 + Math.random() * 20,
  }))
})
</script>

<style scoped>
@keyframes petalFall {
  0% {
    transform: translateY(-5vh) translateX(0) rotate(0deg);
    opacity: 0.6;
  }
  50% {
    opacity: 0.8;
  }
  100% {
    transform: translateY(110vh) translateX(calc(var(--drift, 10px))) rotate(360deg);
    opacity: 0.3;
  }
}

.petal-fall {
  top: -5%;
  animation: petalFall linear infinite;
  --drift: calc((var(--random, 0.5) - 0.5) * 40px);
}
</style>
