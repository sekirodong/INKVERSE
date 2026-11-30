<template>
  <div class="lingji-view" @wheel.prevent="handleWheel">
    <!-- Background Layer -->
    <LingjiStarField :active-domain-index="domainIndex" />

    <!-- Main Content Layer - Constellations -->
    <main class="constellation-main">
      <LingjiConstellation 
        v-for="(domain, idx) in STAR_DOMAINS"
        :key="domain.id" 
        :domain="domain" 
        :is-active="idx === domainIndex" 
      />
    </main>
    
    <!-- Navigation -->
    <LingjiNavigation :active-index="domainIndex" @select="handleDomainChange" />

    <!-- Vignette Overlay -->
    <div class="vignette-overlay"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import LingjiStarField from './lingji/LingjiStarField.vue'
import LingjiConstellation from './lingji/LingjiConstellation.vue'
import LingjiNavigation from './lingji/LingjiNavigation.vue'
import { STAR_DOMAINS } from './lingji/constants'

const domainIndex = ref(0)
let isThrottled = false

function handleDomainChange(newIndex: number) {
  if (newIndex === domainIndex.value || isThrottled) return
  
  isThrottled = true
  domainIndex.value = newIndex
  
  // Reset throttle
  setTimeout(() => { isThrottled = false }, 1000)
}

function handleNext() {
  const next = (domainIndex.value + 1) % STAR_DOMAINS.length
  handleDomainChange(next)
}

function handlePrev() {
  const prev = (domainIndex.value - 1 + STAR_DOMAINS.length) % STAR_DOMAINS.length
  handleDomainChange(prev)
}

function handleWheel(e: WheelEvent) {
  if (Math.abs(e.deltaY) > 20) {
    if (e.deltaY > 0) handleNext()
    else handlePrev()
  }
}

function handleKeyDown(e: KeyboardEvent) {
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') handleNext()
  if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') handlePrev()
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
})
</script>

<style scoped>
.lingji-view {
  position: relative;
  width: 100vw;
  height: 100vh;
  background: #0f172a;
  overflow: hidden;
  color: #f1f5f9;
  font-family: 'Cinzel', serif;
  padding-top: 4rem;
}

.constellation-main {
  position: relative;
  width: 100%;
  height: 100%;
}

/* Vignette Overlay */
.vignette-overlay {
  position: fixed;
  inset: 0;
  pointer-events: none;
  background: radial-gradient(circle at center, transparent 50%, rgba(0, 0, 0, 0.6) 100%);
  z-index: 20;
}
</style>
