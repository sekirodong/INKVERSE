<template>
  <!-- Water-break reveal wrapper -->
  <div class="relative w-full max-w-sm mx-auto">
    <!-- Water ripple background -->
    <div class="absolute inset-0 bg-cyan-200/20 rounded-[40px] pointer-events-none z-0
                animate-[waterRise_0.8s_ease-out_forwards]" />

    <!-- Frosted glass card -->
    <div class="relative z-10 bg-white/40 backdrop-blur-xl rounded-[40px] overflow-hidden
                border border-white/60 shadow-[0_20px_50px_rgba(0,150,255,0.15)]">
      <!-- 头像区 -->
      <div class="relative h-56 overflow-hidden">
        <!-- Water-drop decorations -->
        <div class="absolute top-4 left-4 w-2 h-3 bg-white/60 rounded-full blur-[1px] z-20" />
        <div class="absolute bottom-10 right-6 w-3 h-4 bg-white/60 rounded-full blur-[1px] z-20" />

        <!-- Water-mirror avatar ring -->
        <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 z-10
                    w-32 h-32 rounded-full p-1
                    bg-gradient-to-tr from-cyan-300 to-pink-300
                    shadow-[0_0_24px_rgba(255,255,255,0.7)]">
          <div class="w-full h-full rounded-full overflow-hidden border-2 border-white/80">
            <img :src="avatarUrl" :alt="match.username" class="w-full h-full object-cover" />
          </div>
          <!-- Pulse ring -->
          <div class="absolute inset-0 rounded-full border border-white/50 animate-ping opacity-50" />
        </div>

        <!-- Gradient overlay -->
        <div class="absolute inset-0 bg-gradient-to-t from-slate-900/50 via-transparent to-transparent" />
        <img :src="avatarUrl" :alt="match.username" class="w-full h-full object-cover opacity-30" />

        <!-- Mutual badge -->
        <div v-if="isMutual"
             class="absolute top-4 right-4 z-30 bg-gradient-to-r from-pink-400 to-rose-400 text-white
                    text-xs font-bold px-3 py-1 rounded-full shadow-lg flex items-center gap-1">
          <Droplets :size="10" class="fill-white" /> 互相心动
        </div>

        <!-- Username -->
        <div class="absolute bottom-4 left-5 z-20 text-white">
          <h2 class="text-xl font-bold font-serif">{{ match.username }}</h2>
          <div class="flex gap-2 mt-1 flex-wrap">
            <span v-if="mbtiLabel" class="bg-pink-400/70 backdrop-blur-sm px-2 py-0.5 rounded text-[10px] font-bold">{{ mbtiLabel }}</span>
            <span v-if="zodiacLabel" class="bg-teal-400/70 backdrop-blur-sm px-2 py-0.5 rounded text-[10px]">{{ zodiacLabel }}</span>
            <span v-if="archetypeLabel" class="bg-white/25 backdrop-blur-sm px-2 py-0.5 rounded text-[10px]">{{ archetypeLabel }}</span>
          </div>
        </div>
      </div>

      <!-- 分数摘要 -->
      <div class="px-5 pt-4 pb-3">
        <div class="flex items-center justify-between mb-3">
          <MatchRadarChart :scores="radarScores" />
          <div class="text-right">
            <div class="text-3xl font-bold font-serif" :style="{ color: info.color }">
              {{ Math.round(match.score.total) }}
            </div>
            <div class="text-xs font-bold mt-0.5" :style="{ color: info.color }">{{ info.text }}</div>
            <div class="flex items-center gap-1 mt-1">
              <Star v-for="i in 5" :key="i" :size="10"
                    :fill="i <= Math.round(match.score.total / 20) ? info.color : 'none'"
                    :stroke="info.color" />
            </div>
          </div>
        </div>

        <!-- Poetic quote -->
        <p class="text-[11px] text-center font-serif italic text-slate-500 my-2 px-2 leading-relaxed"
           style="font-family: 'Kaiti', 'STKaiti', serif">
          "{{ info.quote }}"
        </p>

        <div class="space-y-1.5">
          <MatchScoreBar label="画像契合" :value="match.score.profile_score" color="#F09199" />
          <MatchScoreBar label="校园缘分" :value="match.score.campus_score" color="#4dd0e1" />
          <MatchScoreBar label="玄学时机" :value="match.score.meta_score" color="#a78bfa" />
        </div>

        <button @click="expanded = !expanded"
                class="flex items-center gap-1 text-[11px] text-slate-400 mt-2 mx-auto">
          <ChevronUp v-if="expanded" :size="12" />
          <ChevronDown v-else :size="12" />
          {{ expanded ? '收起明细' : '查看评分明细' }}
        </button>
      </div>

      <!-- 明细展开区 -->
      <Transition name="accordion">
        <div v-if="expanded" class="overflow-hidden border-t border-white/30">
          <div class="px-5 pb-3 space-y-3 pt-3">
            <div class="bg-pink-50/60 backdrop-blur-sm rounded-2xl p-3 border border-pink-100/50">
              <div class="text-[10px] text-slate-400 mb-1">恋爱原型组合</div>
              <div class="text-xs font-bold text-pink-400">
                {{ ARCHETYPE[d.profile.archetype_a] || d.profile.archetype_a }}
                &times;
                {{ ARCHETYPE[d.profile.archetype_b] || d.profile.archetype_b }}
              </div>
            </div>

            <div class="flex gap-2">
              <div class="flex-1 bg-white/50 backdrop-blur-sm rounded-2xl p-2.5 text-center border border-white/60">
                <div class="text-[10px] text-slate-400">你的MBTI</div>
                <div class="font-bold text-pink-400">{{ d.profile.mbti_a || '?' }}</div>
              </div>
              <div class="flex-1 bg-white/50 backdrop-blur-sm rounded-2xl p-2.5 text-center border border-white/60">
                <div class="text-[10px] text-slate-400">TA的MBTI</div>
                <div class="font-bold text-pink-400">{{ d.profile.mbti_b || '?' }}</div>
              </div>
            </div>

            <div class="flex gap-2">
              <div class="flex-1 bg-white/50 backdrop-blur-sm rounded-2xl p-2.5 text-center border border-white/60">
                <div class="text-[10px] text-slate-400">今日塔罗</div>
                <div class="font-bold text-sm text-slate-700">{{ d.metaphysics.tarot_card }}</div>
              </div>
              <div class="flex-1 bg-white/50 backdrop-blur-sm rounded-2xl p-2.5 text-center border border-white/60">
                <div class="text-[10px] text-slate-400">星座合盘</div>
                <div class="font-bold text-sm text-slate-700">{{ d.metaphysics.zodiac_a }} × {{ d.metaphysics.zodiac_b }}</div>
              </div>
            </div>

            <div v-if="d.campus.shared_tags.length">
              <div class="text-[10px] text-slate-400 mb-1">共同兴趣</div>
              <div class="flex flex-wrap gap-1">
                <span v-for="tag in d.campus.shared_tags.slice(0, 6)" :key="tag"
                      class="bg-teal-100/70 text-teal-600 text-[10px] px-2 py-0.5 rounded-full border border-teal-100">
                  {{ tag }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </Transition>

      <!-- 操作按钮 -->
      <div class="flex justify-center gap-8 px-5 py-5 border-t border-white/30">
        <!-- Pass: Wind (let it drift away) -->
        <button @click="$emit('pass', match.user_id)"
                class="w-14 h-14 rounded-full bg-white/50 backdrop-blur-md border border-white
                       shadow-md flex items-center justify-center text-slate-400
                       hover:bg-white/80 active:scale-90 transition-all">
          <Wind :size="22" />
        </button>

        <!-- Chat (mutual only) -->
        <button v-if="isMutual" @click="$emit('chat', match.user_id)"
                class="w-14 h-14 rounded-full bg-gradient-to-br from-teal-400 to-cyan-400 text-white
                       flex items-center justify-center shadow-[0_0_16px_rgba(56,189,248,0.5)]
                       active:scale-90 transition-all">
          <MessageCircle :size="20" />
        </button>

        <!-- Like: Droplets (water drop → heart) -->
        <button @click="$emit('like', match.user_id)"
                class="w-14 h-14 rounded-full bg-gradient-to-br from-cyan-300 to-blue-400 text-white
                       flex items-center justify-center
                       shadow-[0_0_20px_rgba(56,189,248,0.6)]
                       hover:shadow-[0_0_28px_rgba(56,189,248,0.8)]
                       active:scale-110 transition-all">
          <Droplets :size="22" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, h, defineComponent } from 'vue'
import { Wind, Droplets, MessageCircle, ChevronDown, ChevronUp, Star } from 'lucide-vue-next'

// ── Types ─────────────────────────────────────────────────────────
interface ScoreDetail {
  profile: { archetype_a: string; archetype_b: string; archetype_score: number; mbti_a: string; mbti_b: string; mbti_score: number }
  campus: { geo: number; circle: number; social: number; same_school: boolean; shared_tags: string[] }
  metaphysics: { zodiac_a: string; zodiac_b: string; zodiac_score: number; tarot_score: number; tarot_card: string; almanac_score: number }
}
export interface MatchUser {
  user_id: number; username: string; score: { total: number; profile_score: number; campus_score: number; meta_score: number; detail: ScoreDetail }
  avatar?: string; mbti?: string; zodiac?: string; archetype?: string; is_mutual?: boolean
}

const props = defineProps<{ match: MatchUser; isMutual?: boolean }>()
defineEmits<{ like: [userId: number]; pass: [userId: number]; chat: [userId: number] }>()

const expanded = ref(false)
const d = computed(() => props.match.score.detail)

const ARCHETYPE: Record<string, string> = {
  idealist: '理想主义者', explorer: '探险家', guardian: '守护者', healer: '治愈者',
  architect: '建筑师', artist: '艺术家', companion: '同行者', sage: '智者',
  appreciator: '欣赏者', harmonizer: '协调者', leader: '领航者', supporter: '追随者',
}

const avatarUrl = computed(() => props.match.avatar || `https://picsum.photos/seed/${props.match.user_id}/200`)
const mbtiLabel = computed(() => props.match.mbti || d.value.profile.mbti_b || '')
const zodiacLabel = computed(() => props.match.zodiac || d.value.metaphysics.zodiac_b || '')
const archetypeLabel = computed(() => ARCHETYPE[d.value.profile.archetype_b] || d.value.profile.archetype_b || '')

const radarScores = computed(() => [
  d.value.profile.archetype_score,
  d.value.profile.mbti_score,
  props.match.score.campus_score,
  d.value.campus.circle,
  props.match.score.meta_score,
])

const info = computed(() => {
  const s = props.match.score.total
  if (s >= 90) return { text: '天作之合', color: '#F09199', quote: '如同春风拂过桃林，水波不兴，却已心动。' }
  if (s >= 80) return { text: '灵魂伴侣', color: '#38bdf8', quote: '两颗灵魂隔水相望，涟漪已无声蔓延至心。' }
  if (s >= 70) return { text: '良缘佳配', color: '#a78bfa', quote: '缘起于水，情深似渊，静候你我相逢。' }
  if (s >= 60) return { text: '需要磨合', color: '#94a3b8', quote: '水流虽急，终将平静；缘分虽浅，亦有情意。' }
  return { text: '缘分尚浅', color: '#cbd5e1', quote: '江湖各有路，他日若相遇，莫忘今朝缘。' }
})

// ── Radar Chart (inline render function component) ─────────────
const RADAR_LABELS = ['精神共鸣', '情感契合', '生活默契', '圈层缘分', '玄学时机']

const MatchRadarChart = defineComponent({
  props: { scores: { type: Array as () => number[], required: true } },
  setup(p) {
    return () => {
      const size = 120, cx = 60, cy = 60, r = 45.6, n = 5
      const angle = (i: number) => (Math.PI * 2 * i) / n - Math.PI / 2
      const pt = (i: number, ratio: number) => ({ x: cx + r * ratio * Math.cos(angle(i)), y: cy + r * ratio * Math.sin(angle(i)) })
      const pts = p.scores.map((s: number, i: number) => pt(i, Math.min(s / 100, 1)))
      const pathD = pts.map((pp: any, i: number) => `${i === 0 ? 'M' : 'L'}${pp.x.toFixed(1)},${pp.y.toFixed(1)}`).join(' ') + ' Z'
      return h('svg', { width: size, height: size, viewBox: `0 0 ${size} ${size}` }, [
        ...[0.25, 0.5, 0.75, 1].map(ratio => {
          const grid = Array.from({ length: n }, (_, i) => pt(i, ratio))
          const d = grid.map((pp: any, i: number) => `${i === 0 ? 'M' : 'L'}${pp.x.toFixed(1)},${pp.y.toFixed(1)}`).join(' ') + 'Z'
          return h('path', { key: ratio, d, fill: 'none', stroke: 'rgba(56,189,248,0.2)', 'stroke-width': '0.5' })
        }),
        ...Array.from({ length: n }, (_, i) => { const { x, y } = pt(i, 1); return h('line', { key: i, x1: cx, y1: cy, x2: x, y2: y, stroke: 'rgba(56,189,248,0.2)', 'stroke-width': '0.5' }) }),
        h('path', { d: pathD, fill: 'url(#radarGrad)', 'fill-opacity': '0.35', stroke: '#38bdf8', 'stroke-width': '1.5' }),
        ...pts.map((pp: any, i: number) => h('circle', { key: i, cx: pp.x, cy: pp.y, r: '2.5', fill: '#38bdf8' })),
        ...RADAR_LABELS.map((label, i) => { const { x, y } = pt(i, 1.28); return h('text', { key: i, x, y, 'text-anchor': 'middle', 'dominant-baseline': 'middle', 'font-size': '6', fill: '#94a3b8', 'font-family': 'serif' }, label) }),
        h('defs', {}, [
          h('linearGradient', { id: 'radarGrad', x1: '0%', y1: '0%', x2: '100%', y2: '100%' }, [
            h('stop', { offset: '0%', 'stop-color': '#38bdf8' }),
            h('stop', { offset: '100%', 'stop-color': '#F09199' }),
          ])
        ])
      ])
    }
  }
})

const MatchScoreBar = defineComponent({
  props: { label: String, value: Number, color: { type: String, default: '#F09199' } },
  setup(p) {
    return () => h('div', { class: 'flex items-center gap-2 text-xs' }, [
      h('span', { class: 'w-16 text-slate-400 shrink-0' }, p.label),
      h('div', { class: 'flex-1 h-1.5 bg-white/50 rounded-full overflow-hidden' }, [
        h('div', { class: 'h-full rounded-full', style: { width: `${p.value}%`, backgroundColor: p.color, transition: 'width 0.7s ease' } })
      ]),
      h('span', { class: 'w-8 text-right font-bold', style: { color: p.color } }, String(Math.round(p.value as number)))
    ])
  }
})
</script>

<style scoped>
.accordion-enter-active, .accordion-leave-active { transition: all 0.3s ease; max-height: 400px; }
.accordion-enter-from, .accordion-leave-to { opacity: 0; max-height: 0; }

@keyframes waterRise {
  from { transform: translateY(100%); opacity: 0; }
  to   { transform: translateY(0);    opacity: 1; }
}
</style>
