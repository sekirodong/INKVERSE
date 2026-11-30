<template>
  <div class="lingji-navigation">
    <!-- Domain Title -->
    <Transition name="title-fade" mode="out-in">
      <div :key="activeIndex" class="domain-title">
        <h2 class="title-text">{{ currentDomain.name }}</h2>
        <div class="title-divider"></div>
        <p class="subtitle-text">{{ currentDomain.subTitle }}</p>
      </div>
    </Transition>

    <!-- Navigation Dots -->
    <div class="nav-dots">
      <!-- Connecting Line -->
      <div class="nav-line"></div>
      
      <button 
        v-for="(domain, idx) in STAR_DOMAINS" 
        :key="domain.id"
        @click="$emit('select', idx)"
        class="nav-dot-button"
      >
        <div 
          class="nav-dot"
          :class="{ active: activeIndex === idx }"
          :style="{ backgroundColor: activeIndex === idx ? domain.accentColor : 'rgba(255, 255, 255, 0.25)' }"
        >
          <div 
            v-if="activeIndex === idx"
            class="dot-glow"
            :style="{ backgroundColor: domain.accentColor }"
          ></div>
        </div>
        
        <!-- Hover Label -->
        <div class="dot-label">{{ domain.name }}</div>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { STAR_DOMAINS } from './constants'

interface Props {
  activeIndex: number
}

const props = defineProps<Props>()
defineEmits<{
  (e: 'select', index: number): void
}>()

const currentDomain = computed(() => STAR_DOMAINS[props.activeIndex])
</script>

<style scoped>
.lingji-navigation {
  position: fixed;
  bottom: 8%;
  left: 50%;
  transform: translateX(-50%);
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1rem;
}

/* Domain Title */
.domain-title {
  text-align: center;
}

.title-text {
  font-size: 1.5rem;
  font-family: serif;
  font-weight: bold;
  letter-spacing: 0.2em;
  color: rgba(255, 255, 255, 0.9);
  text-transform: uppercase;
  text-shadow: 0 0 10px rgba(255, 255, 255, 0.5);
  margin: 0;
}

.title-divider {
  height: 1px;
  width: 3rem;
  background: rgba(255, 255, 255, 0.3);
  margin: 0.5rem auto;
}

.subtitle-text {
  font-size: 0.625rem;
  letter-spacing: 0.3em;
  color: rgba(255, 255, 255, 0.5);
  text-transform: uppercase;
  margin: 0;
}

/* Title Transition */
.title-fade-enter-active,
.title-fade-leave-active {
  transition: all 0.5s ease;
}

.title-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.title-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Navigation Dots */
.nav-dots {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  position: relative;
  margin-top: 0.5rem;
  flex-wrap: wrap;
  max-width: 90vw;
}

@media (min-width: 768px) {
  .nav-dots {
    gap: 2rem;
    flex-wrap: nowrap;
    max-width: none;
  }
}

.nav-line {
  position: absolute;
  top: 50%;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(to right, transparent, rgba(255, 255, 255, 0.2), transparent);
  z-index: -1;
}

.nav-dot-button {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  background: none;
  border: none;
  cursor: pointer;
  padding: 0;
}

.nav-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  transition: all 0.5s ease;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-dot.active {
  width: 12px;
  height: 12px;
}

.dot-glow {
  position: absolute;
  inset: -0.5rem;
  border-radius: 50%;
  filter: blur(0.5rem);
  opacity: 0.5;
}

.dot-label {
  position: absolute;
  bottom: 100%;
  margin-bottom: 0.75rem;
  font-size: 0.625rem;
  color: rgba(255, 255, 255, 0.7);
  white-space: nowrap;
  background: rgba(0, 0, 0, 0.5);
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
  backdrop-filter: blur(4px);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s ease;
}

.nav-dot-button:hover .dot-label {
  opacity: 1;
}
</style>
