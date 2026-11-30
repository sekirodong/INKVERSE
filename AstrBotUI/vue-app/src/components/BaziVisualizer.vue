<script setup lang="ts">
const pillars = [
  { label: '年柱', type: 'earth', name: '戊土' },
  { label: '月柱', type: 'wood', name: '甲木' },
  { label: '日柱', type: 'fire', name: '丙火' },
  { label: '时柱', type: 'water', name: '癸水' },
]

const configs: Record<string, { color: string; icon: string; name: string }> = {
  wood: { color: '#8CB196', icon: '🌱', name: '木' },
  fire: { color: '#F09199', icon: '🔥', name: '火' },
  earth: { color: '#B08D57', icon: '⛰️', name: '土' },
  metal: { color: '#A0A0A0', icon: '⚔️', name: '金' },
  water: { color: '#5A8DB6', icon: '🌊', name: '水' },
}
</script>

<template>
  <div class="flex flex-col gap-4 w-full">
    <div class="flex justify-between items-center px-2">
      <h4 class="font-ink text-lg">我的五行排盘</h4>
      <span class="text-[10px] text-gray-400">AI 精准推演</span>
    </div>
    <div class="grid grid-cols-4 gap-2">
      <div 
        v-for="(p, i) in pillars" 
        :key="i"
        class="flex flex-col items-center gap-2 p-3 bg-white rounded-2xl border border-gray-100 shadow-sm min-w-[70px] hover:-translate-y-1 transition-transform"
      >
        <div 
          class="w-10 h-10 rounded-full flex items-center justify-center text-xl shadow-inner"
          :style="{ backgroundColor: configs[p.type].color + '20', color: configs[p.type].color }"
        >
          {{ configs[p.type].icon }}
        </div>
        <div class="text-[10px] font-bold opacity-60">{{ p.label }}</div>
        <div class="text-xs font-ink font-bold" :style="{ color: configs[p.type].color }">{{ configs[p.type].name }}</div>
      </div>
    </div>
    <div class="bg-rouge/5 p-4 rounded-2xl border border-rouge/10 mt-2">
      <p class="text-xs leading-relaxed text-ink/80 italic">
        "你是温和的<span class="text-rouge font-bold">小太阳（丙火）</span>，虽然今天水气较重，但有甲木相生，能量依然满满哦！"
      </p>
    </div>
  </div>
</template>
