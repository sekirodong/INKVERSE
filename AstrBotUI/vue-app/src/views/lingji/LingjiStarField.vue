<template>
  <div class="star-field">
    <!-- Deep Space Background -->
    <div class="space-bg"></div>
    
    <!-- Nebulae clouds that change color based on domain -->
    <div 
      class="nebula"
      :class="{ 'fade-in': true }"
      :style="nebulaStyle"
    ></div>

    <!-- The 10x10 Celestial Grid -->
    <div class="grid-container">
      <div class="celestial-grid">
        <div 
          v-for="i in 100" 
          :key="i"
          class="grid-cell"
          :style="{ animationDelay: `${((i - 1) % 10) * 0.05 + Math.floor((i - 1) / 10) * 0.05}s` }"
        ></div>
      </div>
    </div>
    
    <!-- Distant Stars -->
    <div class="stars-container">
      <div 
        v-for="star in randomStars" 
        :key="star.id"
        class="distant-star"
        :style="star.style"
      ></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'

interface Props {
  activeDomainIndex: number
}

const props = defineProps<Props>()

// Nebula color based on domain
const nebulaStyle = computed(() => {
  const colors = [
    'radial-gradient(circle at 50% 50%, rgba(34, 211, 238, 0.15), transparent 70%)', // Cyan
    'radial-gradient(circle at 50% 50%, rgba(245, 158, 11, 0.15), transparent 70%)', // Gold
    'radial-gradient(circle at 50% 50%, rgba(16, 185, 129, 0.15), transparent 70%)'  // Green
  ]
  return { background: colors[props.activeDomainIndex] || colors[0] }
})

// Generate random stars on mount
interface StarStyle {
  id: number
  style: {
    top: string
    left: string
    width: string
    height: string
    opacity: number
    animationDuration: string
  }
}

const randomStars = ref<StarStyle[]>([])

onMounted(() => {
  randomStars.value = Array.from({ length: 50 }, (_, i) => ({
    id: i,
    style: {
      top: `${Math.random() * 100}%`,
      left: `${Math.random() * 100}%`,
      width: `${Math.random() * 2 + 1}px`,
      height: `${Math.random() * 2 + 1}px`,
      opacity: Math.random() * 0.5 + 0.1,
      animationDuration: `${Math.random() * 5 + 3}s`
    }
  }))
})
</script>

<style scoped>
.star-field {
  position: absolute;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  pointer-events: none;
}

.space-bg {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at center, #1e293b, #020617 70%, #000 100%);
  transition: background 1s ease;
}

.nebula {
  position: absolute;
  inset: 0;
  opacity: 0;
  transition: opacity 2s ease, background 1.5s ease;
}

.nebula.fade-in {
  opacity: 0.4;
}

.grid-container {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.celestial-grid {
  width: 100%;
  height: 100%;
  max-width: 56rem;
  max-height: 80vh;
  display: grid;
  grid-template-columns: repeat(10, 1fr);
  grid-template-rows: repeat(10, 1fr);
  border: 1px solid rgba(255, 255, 255, 0.05);
  opacity: 0.3;
}

.grid-cell {
  border: 1px solid rgba(255, 255, 255, 0.05);
  animation: gridPulse 0.8s ease-in-out;
}

@keyframes gridPulse {
  0%, 100% { 
    border-color: rgba(255, 255, 255, 0.05);
    transform: scale(1);
  }
  50% { 
    border-color: rgba(255, 255, 255, 0.2);
    transform: scale(1.05);
  }
}

.stars-container {
  position: absolute;
  inset: 0;
}

.distant-star {
  position: absolute;
  border-radius: 50%;
  background: white;
  animation: twinkle infinite ease-in-out;
}

@keyframes twinkle {
  0%, 100% { 
    opacity: 0.2; 
    transform: scale(1); 
  }
  50% { 
    opacity: 0.8; 
    transform: scale(1.2); 
  }
}
</style>
