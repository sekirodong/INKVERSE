<template>
  <div class="min-h-screen song-canvas">
    <!-- Fixed Header Spacer -->
    <div class="h-20 sm:h-24"></div>

    <div class="px-4 sm:px-6 lg:px-8 pb-12 max-w-[1320px] mx-auto">
      <!-- Loading State with Song-Dynasty Skeleton -->
      <div v-if="authStore.loading" class="space-y-6 animate-pulse">
        <div class="h-16 bg-paper-card/70 rounded-2xl border border-ink/10"></div>
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div class="lg:col-span-7 h-[460px] bg-paper-card/70 rounded-2xl border border-ink/10 p-6"></div>
          <div class="lg:col-span-5 space-y-4">
            <div class="h-[280px] bg-paper-card/70 rounded-2xl border border-ink/10 p-6"></div>
            <div class="h-[164px] bg-paper-card/70 rounded-2xl border border-ink/10 p-6"></div>
          </div>
        </div>
      </div>

      <!-- Unauthenticated State -->
      <div v-else-if="!authStore.isAuthenticated" class="min-h-[68vh] flex items-center justify-center">
        <div class="song-card max-w-md w-full px-8 py-12 text-center space-y-5">
          <div class="w-16 h-16 rounded-2xl bg-rouge/10 border border-rouge/20 mx-auto flex items-center justify-center">
            <User :size="30" class="text-rouge" />
          </div>
          <div class="space-y-2">
            <h2 class="text-2xl font-ink font-semibold text-ink tracking-wider">未入墨境</h2>
            <p class="text-sm text-ink-soft leading-relaxed">
              请先登录您的墨友账号，开启每日一签、八字排盘与灵魂探索。
            </p>
          </div>
          <button
            type="button"
            @click="router.push({ name: 'Login' })"
            class="mt-2 inline-flex items-center justify-center px-8 py-3 bg-rouge text-white text-sm font-ink tracking-widest rounded-xl hover:bg-rouge/90 transition-colors cursor-pointer"
          >
            前往登录
          </button>
        </div>
      </div>

      <!-- Main Editorial Scroll Content (方向 A: 宋韵宣纸 · 留白画卷) -->
      <main v-else class="space-y-6 lg:space-y-8">
        <!-- Editorial Masthead -->
        <section class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-ink/10">
          <div class="space-y-2">
            <div class="inline-flex items-center gap-2 text-xs text-ink-soft">
              <span class="song-seal text-[11px] px-1.5 py-0.5">{{ currentShichen.name }}</span>
              <span>{{ currentShichen.greeting }}，{{ authStore.username || '墨友' }}</span>
            </div>
            <h1 class="text-2xl sm:text-3xl font-ink font-semibold text-ink tracking-wider leading-snug">
              融汇古今智慧，探索灵魂边界
            </h1>
          </div>

          <div class="flex items-center gap-3 self-start sm:self-end">
            <button
              type="button"
              @click="router.push('/soul-report')"
              class="px-4 py-2 rounded-xl border border-bamboo/35 bg-bamboo/10 text-bamboo text-xs sm:text-sm font-ink tracking-wider hover:bg-bamboo/15 transition-colors cursor-pointer"
            >
              查看灵魂报告
            </button>
            <button
              type="button"
              @click="router.push('/tarot')"
              class="px-4 py-2 rounded-xl bg-rouge text-white text-xs sm:text-sm font-ink tracking-wider hover:bg-rouge/90 transition-colors cursor-pointer"
            >
              启今日塔罗
            </button>
          </div>
        </section>

        <!-- Asymmetric 7:5 Editorial Scroll Grid -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
          <!-- Left 7 Columns: Daily Omikuji Ritual Stage + Daily Fortune Ledger -->
          <div class="lg:col-span-7 space-y-6">
            <!-- Daily Omikuji Card -->
            <section class="song-card px-5 sm:px-8 py-6 sm:py-8 relative overflow-hidden">
              <div class="flex items-center justify-between mb-6 pb-4 border-b border-ink/10">
                <div>
                  <h2 class="text-lg sm:text-xl font-ink font-semibold text-ink tracking-widest">
                    每日一签
                  </h2>
                  <p class="text-xs text-ink-soft mt-1">
                    静心轻摇竹筒，得今日一念指引
                  </p>
                </div>
                <span class="song-seal text-xs px-2 py-1">签文</span>
              </div>

              <div class="w-full flex justify-center py-2">
                <OmikujiCheckIn />
              </div>
            </section>

            <!-- Daily Fortune Ledger (今日运势简笺) -->
            <section class="song-card px-5 sm:px-7 py-5 sm:py-6">
              <div class="flex items-center justify-between mb-4">
                <h3 class="text-base sm:text-lg font-ink font-semibold text-ink tracking-wider">
                  今日运势简笺
                </h3>
                <span class="text-xs text-ink-soft">{{ formattedDate }}</span>
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div class="rounded-xl bg-paper/80 border border-ink/10 p-4 flex items-start gap-3.5">
                  <div class="w-9 h-9 rounded-lg bg-rouge/10 border border-rouge/25 flex items-center justify-center flex-shrink-0">
                    <span class="text-rouge font-ink font-semibold text-sm">吉</span>
                  </div>
                  <div class="space-y-1">
                    <h4 class="text-sm font-ink font-semibold text-ink">事业与学业</h4>
                    <p class="text-xs text-ink-muted leading-relaxed">
                      气脉清明，宜整理要务、稳步推进关键决策。
                    </p>
                  </div>
                </div>

                <div class="rounded-xl bg-paper/80 border border-ink/10 p-4 flex items-start gap-3.5">
                  <div class="w-9 h-9 rounded-lg bg-bamboo/10 border border-bamboo/25 flex items-center justify-center flex-shrink-0">
                    <span class="text-bamboo font-ink font-semibold text-sm">和</span>
                  </div>
                  <div class="space-y-1">
                    <h4 class="text-sm font-ink font-semibold text-ink">人际与情缘</h4>
                    <p class="text-xs text-ink-muted leading-relaxed">
                      宜坦诚相待，留三分余地，细水长流见真意。
                    </p>
                  </div>
                </div>
              </div>
            </section>
          </div>

          <!-- Right 5 Columns: Six Realms Exploration + Community Salon -->
          <aside class="lg:col-span-5 space-y-6">
            <!-- Six Realms Grid -->
            <section class="space-y-3.5">
              <div class="flex items-baseline justify-between px-1">
                <h2 class="text-base sm:text-lg font-ink font-semibold text-ink tracking-wider">
                  六境探索
                </h2>
                <span class="text-xs text-ink-soft">择一境而入</span>
              </div>
              <NewFeatureGrid />
            </section>

            <!-- Community Salon (雅集热议) -->
            <section class="song-card px-5 sm:px-6 py-5">
              <div class="flex items-center justify-between mb-4 pb-3 border-b border-ink/10">
                <h3 class="text-base font-ink font-semibold text-ink tracking-wider">
                  雅集清谈
                </h3>
                <button
                  type="button"
                  @click="router.push('/peachblossom')"
                  class="text-xs text-bamboo hover:text-ink transition-colors cursor-pointer"
                >
                  前往桃花谭
                </button>
              </div>

              <ul class="divide-y divide-ink/10">
                <li
                  v-for="topic in salonTopics"
                  :key="topic.tag"
                  class="py-3 first:pt-0 last:pb-0 flex items-center justify-between gap-3"
                >
                  <div class="min-w-0">
                    <span class="inline-block text-[11px] font-ink text-bamboo bg-bamboo/10 px-2 py-0.5 rounded mr-2">
                      {{ topic.tag }}
                    </span>
                    <span class="text-sm text-ink-muted">{{ topic.title }}</span>
                  </div>
                </li>
              </ul>
            </section>
          </aside>
        </div>
      </main>

      <!-- Version Info -->
      <div class="mt-10">
        <VersionInfo />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { User } from 'lucide-vue-next'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import OmikujiCheckIn from '../components/OmikujiCheckIn.vue'
import NewFeatureGrid from '../components/NewFeatureGrid.vue'
import VersionInfo from '../components/VersionInfo.vue'

const router = useRouter()
const authStore = useAuthStore()

const salonTopics = [
  { tag: '签运', title: '今日抽得上吉签，记一笔心境变化' },
  { tag: '八字', title: '流年五行偏燥时，如何借日常作息调和' },
  { tag: '塔罗', title: '面对人生岔路，凯尔特十字牌阵的复盘心得' },
]

const currentShichen = computed(() => {
  const hour = new Date().getHours()
  if (hour >= 23 || hour < 1) return { name: '子时', greeting: '夜深静思' }
  if (hour < 3) return { name: '丑时', greeting: '万籁俱寂' }
  if (hour < 5) return { name: '寅时', greeting: '晨露未晞' }
  if (hour < 7) return { name: '卯时', greeting: '晨光初启' }
  if (hour < 9) return { name: '辰时', greeting: '清风徐来' }
  if (hour < 11) return { name: '巳时', greeting: '日升中天' }
  if (hour < 13) return { name: '午时', greeting: '午间小憩' }
  if (hour < 15) return { name: '未时', greeting: '茶烟袅袅' }
  if (hour < 17) return { name: '申时', greeting: '申时清朗' }
  if (hour < 19) return { name: '酉时', greeting: '暮色温柔' }
  if (hour < 21) return { name: '戌时', greeting: '华灯初上' }
  return { name: '亥时', greeting: '夜色归宁' }
})

const formattedDate = computed(() => {
  const now = new Date()
  return `${now.getFullYear()}年${now.getMonth() + 1}月${now.getDate()}日`
})

onMounted(() => {
  if (authStore.isAuthenticated && !authStore.user) {
    authStore.fetchCurrentUser()
  }
})

onUnmounted(() => {
  authStore.clearError()
})
</script>
