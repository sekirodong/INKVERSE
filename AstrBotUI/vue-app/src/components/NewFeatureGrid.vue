<template>
  <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
    <button
      v-for="feature in features"
      :key="feature.id"
      type="button"
      @click="handleFeatureClick(feature)"
      class="group song-card song-card-interactive w-full text-left px-4 py-3.5 flex items-center gap-3.5 cursor-pointer"
    >
      <!-- Mineral-Pigment Seal Icon -->
      <div
        class="w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 border transition-colors duration-200"
        :class="feature.badgeClass"
      >
        <component
          :is="feature.icon"
          :size="18"
          :stroke-width="1.6"
          class="transition-transform duration-200 group-hover:scale-105"
        />
      </div>

      <!-- Title & Poetic Subtitle -->
      <div class="min-w-0 flex-1">
        <div class="flex items-center justify-between gap-2">
          <h3 class="text-sm sm:text-[15px] font-ink font-semibold text-ink tracking-wide truncate">
            {{ feature.title }}
          </h3>
          <ChevronRight
            :size="15"
            class="text-ink-soft flex-shrink-0 transition-transform duration-200 group-hover:translate-x-0.5 group-hover:text-rouge"
          />
        </div>
        <p class="text-xs text-ink-soft mt-0.5 truncate">
          {{ feature.subtitle }}
        </p>
      </div>
    </button>
  </div>
</template>

<script setup lang="ts">
import { Sparkles, Calculator, Scroll, Puzzle, Compass, Heart, ChevronRight } from 'lucide-vue-next'
import { useRouter } from 'vue-router'

const router = useRouter()

interface Feature {
  id: string
  title: string
  subtitle: string
  icon: any
  badgeClass: string
  route: string | null
}

const features: Feature[] = [
  {
    id: 'divination',
    title: 'AI 塔罗占卜',
    subtitle: '牌阵映心，观照当下惑境',
    icon: Sparkles,
    badgeClass: 'bg-rouge/10 text-rouge border-rouge/20 group-hover:bg-rouge/15',
    route: '/tarot',
  },
  {
    id: 'bazi',
    title: '八字排盘',
    subtitle: '四柱干支，洞见五行流年',
    icon: Scroll,
    badgeClass: 'bg-bamboo/10 text-bamboo border-bamboo/25 group-hover:bg-bamboo/15',
    route: '/bazi',
  },
  {
    id: 'ziwei',
    title: '灵宫九数',
    subtitle: '生命灵数与内在能量图谱',
    icon: Calculator,
    badgeClass: 'bg-gamboge/10 text-gamboge border-gamboge/25 group-hover:bg-gamboge/15',
    route: '/nine-numbers',
  },
  {
    id: 'mbti',
    title: '灵魂 MBTI',
    subtitle: '人格原型与深层心智画像',
    icon: Puzzle,
    badgeClass: 'bg-indigo/10 text-indigo border-indigo/20 group-hover:bg-indigo/15',
    route: '/mbti',
  },
  {
    id: 'lingji',
    title: '灵迹心镜',
    subtitle: '静坐对话，听见潜意识回响',
    icon: Compass,
    badgeClass: 'bg-ink/5 text-ink border-ink/15 group-hover:bg-ink/10',
    route: '/lingji',
  },
  {
    id: 'peachblossom',
    title: '桃花谭',
    subtitle: '以命理与灵魂频率寻觅同频人',
    icon: Heart,
    badgeClass: 'bg-rouge/10 text-rouge border-rouge/20 group-hover:bg-rouge/15',
    route: '/peachblossom',
  },
]

const handleFeatureClick = (feature: Feature) => {
  if (feature.route) {
    router.push(feature.route)
  }
}
</script>
