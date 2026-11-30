<template>
  <div class="ritual-container">
    <!-- 能量光环 -->
    <div class="energy-ring" :class="{ pulsing: phase === 'channeling' }">
      <div class="ring-inner"></div>
      <div class="ring-outer"></div>
      <div class="ring-glow"></div>
    </div>

    <!-- 洗牌动画 -->
    <div v-if="phase === 'shuffling'" class="shuffle-container">
      <div 
        v-for="i in 7" 
        :key="i" 
        class="shuffle-card"
        :style="getShuffleStyle(i)"
      >
        <div class="card-back">
          <div class="card-pattern"></div>
        </div>
      </div>
    </div>

    <!-- 水晶球/能量聚焦 -->
    <div v-if="phase === 'channeling'" class="crystal-orb">
      <div class="orb-core"></div>
      <div class="orb-swirl"></div>
      <div class="orb-particles">
        <span v-for="i in 12" :key="i" class="particle" :style="getParticleStyle(i)"></span>
      </div>
    </div>

    <!-- 引导文字 -->
    <div class="ritual-text" :class="{ visible: showText }">
      <p class="main-text">{{ currentText }}</p>
      <p class="sub-text">{{ subText }}</p>
    </div>

    <!-- 手掌感应区域 -->
    <div 
      v-if="phase === 'sensing'"
      class="palm-sensor"
      @touchstart="startSensing"
      @touchend="endSensing"
      @mousedown="startSensing"
      @mouseup="endSensing"
    >
      <div class="palm-icon">🖐️</div>
      <div class="sensor-ring" :class="{ active: isSensing }"></div>
      <p class="sensor-hint">将手掌放在此处，心中默念问题</p>
      <div class="progress-bar" v-if="isSensing">
        <div class="progress-fill" :style="{ width: sensingProgress + '%' }"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'

// Props
const props = defineProps<{
  phase?: 'idle' | 'channeling' | 'shuffling' | 'sensing' | 'revealing'
  autoStart?: boolean
}>()

// Emits
const emit = defineEmits<{
  (e: 'phase-complete', phase: string): void
  (e: 'sensing-complete', duration: number): void
}>()

// State
const isActive = ref(false)
const showText = ref(false)
const currentText = ref('')
const subText = ref('')
const isSensing = ref(false)
const sensingProgress = ref(0)
const sensingStartTime = ref(0)
let sensingInterval: number | null = null

// 仪式文字序列
const ritualTexts = {
  channeling: [
    { main: '墨墨感受到你的能量波动...', sub: '✨ 正在连接星辰 ✨' },
    { main: '宇宙的讯息正在汇聚...', sub: '🌙 请保持内心平静 🌙' },
  ],
  shuffling: [
    { main: '塔罗牌正在洗牌...', sub: '🔮 命运之轮开始转动 🔮' },
    { main: '每一次洗牌都是缘分的重组', sub: '💫 让直觉引导你 💫' },
  ],
  sensing: [
    { main: '请将手掌放在光环上', sub: '🖐️ 感受能量的流动 🖐️' },
  ],
  revealing: [
    { main: '命运之门即将开启...', sub: '✨ 准备接收指引 ✨' },
  ],
}

// 烟雾粒子样式
function getSmokeStyle(index: number) {
  const delay = (index - 1) * 0.8
  const size = 80 + Math.random() * 120
  const x = Math.random() * 100
  const duration = 8 + Math.random() * 4
  
  return {
    left: `${x}%`,
    width: `${size}px`,
    height: `${size}px`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`,
  }
}



// 洗牌卡片样式
function getShuffleStyle(index: number) {
  const centerIndex = 4
  const offset = (index - centerIndex) * 15
  const rotation = (index - centerIndex) * 5
  const delay = (index - 1) * 0.1
  
  return {
    transform: `translateX(${offset}px) rotate(${rotation}deg)`,
    animationDelay: `${delay}s`,
    zIndex: 10 - Math.abs(index - centerIndex),
  }
}

// 粒子样式
function getParticleStyle(index: number) {
  const angle = (index / 12) * 360
  const radius = 60 + Math.random() * 20
  const duration = 2 + Math.random() * 2
  const delay = Math.random() * 2
  
  return {
    '--angle': `${angle}deg`,
    '--radius': `${radius}px`,
    animationDuration: `${duration}s`,
    animationDelay: `${delay}s`,
  }
}

// 开始感应
function startSensing() {
  isSensing.value = true
  sensingStartTime.value = Date.now()
  sensingProgress.value = 0
  
  sensingInterval = window.setInterval(() => {
    const elapsed = Date.now() - sensingStartTime.value
    sensingProgress.value = Math.min((elapsed / 3000) * 100, 100)
    
    if (sensingProgress.value >= 100) {
      endSensing()
      emit('sensing-complete', elapsed)
    }
  }, 50)
}

// 结束感应
function endSensing() {
  isSensing.value = false
  if (sensingInterval) {
    clearInterval(sensingInterval)
    sensingInterval = null
  }
}

// 监听阶段变化
watch(() => props.phase, (newPhase) => {
  if (newPhase && newPhase !== 'idle') {
    isActive.value = true
    const texts = ritualTexts[newPhase as keyof typeof ritualTexts]
    if (texts && texts.length > 0) {
      const randomText = texts[Math.floor(Math.random() * texts.length)]
      currentText.value = randomText.main
      subText.value = randomText.sub
      showText.value = true
    }
  } else {
    isActive.value = false
    showText.value = false
  }
}, { immediate: true })

// 自动启动
onMounted(() => {
  if (props.autoStart) {
    isActive.value = true
  }
})

// 清理
onUnmounted(() => {
  if (sensingInterval) {
    clearInterval(sensingInterval)
  }
})
</script>

<style scoped>
.ritual-container {
  position: relative;
  width: 100% !important;
  max-width: 800px !important;
  min-width: 600px;
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: visible;
  background: transparent;
  border: none;
}

/* 能量光环 */
.energy-ring {
  position: absolute;
  width: 200px;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ring-inner {
  position: absolute;
  width: 120px;
  height: 120px;
  border: 2px solid rgba(251, 191, 36, 0.5);
  border-radius: 50%;
  animation: ringPulse 2s ease-in-out infinite;
}

.ring-outer {
  position: absolute;
  width: 180px;
  height: 180px;
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 50%;
  animation: ringPulse 2s ease-in-out infinite 0.5s;
}

.ring-glow {
  position: absolute;
  width: 150px;
  height: 150px;
  background: radial-gradient(circle, rgba(251, 191, 36, 0.2), transparent 70%);
  border-radius: 50%;
  filter: blur(10px);
  animation: glowPulse 3s ease-in-out infinite;
}

.energy-ring.pulsing .ring-inner,
.energy-ring.pulsing .ring-outer {
  animation: ringPulseIntense 1s ease-in-out infinite;
}

@keyframes ringPulse {
  0%, 100% { transform: scale(1); opacity: 0.5; }
  50% { transform: scale(1.1); opacity: 1; }
}

@keyframes ringPulseIntense {
  0%, 100% { transform: scale(1); opacity: 0.7; }
  50% { transform: scale(1.2); opacity: 1; }
}

@keyframes glowPulse {
  0%, 100% { opacity: 0.5; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.2); }
}

/* 洗牌动画 */
.shuffle-container {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.shuffle-card {
  position: absolute;
  width: 60px;
  height: 90px;
  animation: shuffleCard 0.8s ease-in-out infinite alternate;
}

.card-back {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #2d1b4e, #1a0f2e);
  border: 2px solid rgba(251, 191, 36, 0.5);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.4);
}

.card-pattern {
  width: 40px;
  height: 60px;
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 4px;
  background: 
    radial-gradient(circle at 50% 30%, rgba(251, 191, 36, 0.2), transparent 40%),
    radial-gradient(circle at 50% 70%, rgba(251, 191, 36, 0.2), transparent 40%);
}

@keyframes shuffleCard {
  0% {
    transform: translateX(var(--offset, 0)) rotate(var(--rotation, 0)) translateY(0);
  }
  50% {
    transform: translateX(0) rotate(0) translateY(-20px);
  }
  100% {
    transform: translateX(calc(var(--offset, 0) * -1)) rotate(calc(var(--rotation, 0) * -1)) translateY(0);
  }
}


/* 水晶球 */
.crystal-orb {
  position: relative;
  width: 120px;
  height: 120px;
}

.orb-core {
  position: absolute;
  inset: 20px;
  background: radial-gradient(circle at 30% 30%, rgba(200, 180, 255, 0.8), rgba(100, 80, 180, 0.6), rgba(50, 30, 100, 0.8));
  border-radius: 50%;
  box-shadow: 
    inset 0 0 30px rgba(255, 255, 255, 0.3),
    0 0 40px rgba(150, 120, 255, 0.5);
  animation: orbGlow 2s ease-in-out infinite;
}

.orb-swirl {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  background: conic-gradient(from 0deg, transparent, rgba(255, 255, 255, 0.1), transparent);
  animation: orbSwirl 4s linear infinite;
}

@keyframes orbGlow {
  0%, 100% { box-shadow: inset 0 0 30px rgba(255, 255, 255, 0.3), 0 0 40px rgba(150, 120, 255, 0.5); }
  50% { box-shadow: inset 0 0 40px rgba(255, 255, 255, 0.5), 0 0 60px rgba(150, 120, 255, 0.8); }
}

@keyframes orbSwirl {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.orb-particles {
  position: absolute;
  inset: 0;
}

.particle {
  position: absolute;
  width: 4px;
  height: 4px;
  background: #fbbf24;
  border-radius: 50%;
  left: 50%;
  top: 50%;
  animation: particleOrbit 3s linear infinite;
  box-shadow: 0 0 6px #fbbf24;
}

@keyframes particleOrbit {
  from {
    transform: rotate(var(--angle, 0deg)) translateX(var(--radius, 50px)) rotate(calc(var(--angle, 0deg) * -1));
  }
  to {
    transform: rotate(calc(var(--angle, 0deg) + 360deg)) translateX(var(--radius, 50px)) rotate(calc((var(--angle, 0deg) + 360deg) * -1));
  }
}

/* 仪式文字 */
.ritual-text {
  position: absolute;
  bottom: 30px;
  text-align: center;
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.5s ease;
}

.ritual-text.visible {
  opacity: 1;
  transform: translateY(0);
}

.main-text {
  color: #fbbf24;
  font-size: 1.1rem;
  font-weight: 500;
  margin: 0 0 8px 0;
  text-shadow: 0 0 20px rgba(251, 191, 36, 0.5);
}

.sub-text {
  color: rgba(251, 191, 36, 0.7);
  font-size: 0.85rem;
  margin: 0;
}

/* 手掌感应 */
.palm-sensor {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.palm-icon {
  font-size: 4rem;
  animation: palmFloat 2s ease-in-out infinite;
}

@keyframes palmFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.sensor-ring {
  position: absolute;
  width: 120px;
  height: 120px;
  border: 2px dashed rgba(251, 191, 36, 0.5);
  border-radius: 50%;
  transition: all 0.3s ease;
}

.sensor-ring.active {
  border-color: #fbbf24;
  box-shadow: 0 0 30px rgba(251, 191, 36, 0.5);
  animation: sensorPulse 0.5s ease-in-out infinite;
}

@keyframes sensorPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.sensor-hint {
  color: rgba(251, 191, 36, 0.8);
  font-size: 0.9rem;
  margin: 0;
}

.progress-bar {
  width: 150px;
  height: 4px;
  background: rgba(251, 191, 36, 0.2);
  border-radius: 2px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #fbbf24, #f59e0b);
  transition: width 0.1s linear;
}
</style>
