<template>
  <div class="constellation-layer">
    <div class="constellation-container">
      <Transition name="constellation" mode="out-in">
        <div v-if="isActive" :key="domain.id" class="constellation-content">
          <!-- Connection Lines (SVG) -->
          <svg class="connection-lines">
            <line 
              v-for="(line, i) in lines" 
              :key="line.id"
              :x1="line.x1"
              :y1="line.y1"
              :x2="line.x2"
              :y2="line.y2"
              :stroke="domain.themeColor"
              stroke-width="2"
              stroke-opacity="0.3"
              class="connection-line"
              :style="{ animationDelay: `${0.5 + i * 0.1}s` }"
            />
          </svg>

          <!-- Stars (Nodes) -->
          <div 
            v-for="(star, index) in domain.stars" 
            :key="star.id"
            class="star-node"
            :style="getStarStyle(star, index)"
            @click="handleStarClick(star)"
          >
            <!-- Glow Halo -->
            <div 
              class="star-glow"
              :style="{ backgroundColor: domain.accentColor }"
            ></div>
            
            <!-- Star Body -->
            <div 
              class="star-body"
              :style="{ 
                backgroundColor: `${domain.themeColor}10`,
                color: domain.themeColor,
                borderColor: 'rgba(255, 255, 255, 0.2)'
              }"
            >
              <component :is="getIcon(star.icon)" :size="24" :stroke-width="1.5" />
            </div>

            <!-- Label -->
            <div 
              class="star-label"
              :style="{ animationDelay: `${1 + index * 0.1}s` }"
            >
              <div class="star-name" :style="{ color: domain.themeColor }">
                {{ star.name }}
              </div>
              <div class="star-desc" :style="{ color: domain.themeColor }">
                {{ star.description }}
              </div>
            </div>
          </div>
        </div>
      </Transition>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Sparkles, Scroll, Sun, Trophy, MessageCircle, CheckSquare, Settings,
  Heart, Users, Share2, Store, Swords, Coins, Backpack, UserCircle
} from 'lucide-vue-next'
import type { StarDomain, Star } from './types'

interface Props {
  domain: StarDomain
  isActive: boolean
}

const props = defineProps<Props>()
const router = useRouter()

// Icon mapping
const iconMap: Record<string, any> = {
  Sparkles, Scroll, Sun, Trophy, MessageCircle, CheckSquare, Settings,
  Heart, Users, Share2, Store, Swords, Coins, Backpack, UserCircle
}

function getIcon(iconName: string) {
  return iconMap[iconName] || Sparkles
}

// Icon size is now uniform

// Calculate SVG lines based on percentage coordinates
// Stars are positioned at (x*10 + 5)%, so lines connect to the same points
const lines = computed(() => {
  return props.domain.connections.map(([startIdx, endIdx]) => {
    const start = props.domain.stars[startIdx]
    const end = props.domain.stars[endIdx]
    return {
      x1: `${start.x * 10 + 5}%`,
      y1: `${start.y * 10 + 5}%`,
      x2: `${end.x * 10 + 5}%`,
      y2: `${end.y * 10 + 5}%`,
      id: `${start.id}-${end.id}`
    }
  })
})

// Position star at the same point as line endpoints
function getStarStyle(star: Star, index: number) {
  return {
    left: `${star.x * 10 + 5}%`,
    top: `${star.y * 10 + 5}%`,
    animationDelay: `${0.2 + index * 0.1}s`
  }
}

function handleStarClick(star: Star) {
  if (star.route) {
    router.push(star.route)
  }
}
</script>

<style scoped>
.constellation-layer {
  position: absolute;
  inset: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.constellation-container {
  width: 100%;
  height: 100%;
  max-width: 56rem;
  max-height: 80vh;
  position: relative;
  perspective: 1000px;
  transform: translateY(-80px);
}

.constellation-content {
  width: 100%;
  height: 100%;
  position: relative;
}

/* Transition animations */
.constellation-enter-active {
  transition: all 0.8s cubic-bezier(0.16, 1, 0.3, 1);
}

.constellation-leave-active {
  transition: all 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}

.constellation-enter-from {
  opacity: 0;
  transform: scale(2) translateZ(100px);
  filter: blur(10px);
}

.constellation-leave-to {
  opacity: 0;
  transform: scale(0.5) translateZ(-500px);
  filter: blur(10px);
}

/* Connection Lines */
.connection-lines {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
}

.connection-line {
  stroke-dasharray: 1000;
  stroke-dashoffset: 1000;
  animation: drawLine 1.5s ease forwards;
}

@keyframes drawLine {
  to {
    stroke-dashoffset: 0;
  }
}

/* Star Nodes */
.star-node {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  pointer-events: auto;
  cursor: pointer;
  transform: translate(-50%, -50%);
  animation: starAppear 0.5s ease forwards;
  opacity: 0;
}

@keyframes starAppear {
  from {
    opacity: 0;
    transform: translate(-50%, -50%) scale(0);
  }
  to {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1);
  }
}

.star-node:hover {
  z-index: 50;
}

.star-node:hover .star-body {
  transform: scale(1.2);
  border-color: rgba(255, 255, 255, 0.6) !important;
  box-shadow: 0 0 25px rgba(255, 255, 255, 0.3);
}

.star-node:hover .star-glow {
  opacity: 0.6;
}

/* Star Size - Uniform */
.star-body {
  width: 3.5rem;
  height: 3.5rem;
}

/* Star Glow */
.star-glow {
  position: absolute;
  inset: -0.5rem;
  border-radius: 50%;
  filter: blur(1rem);
  opacity: 0;
  transition: opacity 0.5s ease;
}

/* Star Body */
.star-body {
  position: relative;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 0 15px rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(4px);
  transition: all 0.3s ease;
  z-index: 10;
}

/* Star Label */
.star-label {
  position: absolute;
  top: 100%;
  margin-top: 0.5rem;
  text-align: center;
  white-space: nowrap;
  animation: labelAppear 0.5s ease forwards;
  opacity: 0;
}

@keyframes labelAppear {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.star-name {
  font-size: 0.875rem;
  font-weight: bold;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.star-desc {
  font-size: 0.625rem;
  opacity: 0.6;
  letter-spacing: 0.05em;
}
</style>
