<template>
  <div class="flex flex-col min-h-screen song-canvas max-w-md mx-auto relative">
    <!-- Fixed Header Spacer -->
    <div class="h-[68px] shrink-0"></div>

    <!-- Loading State -->
    <div v-if="authStore.loading" class="flex-1 overflow-y-auto no-scrollbar pb-24 px-4 pt-4 space-y-4 animate-pulse">
      <div class="h-16 bg-paper-card rounded-2xl border border-ink/10"></div>
      <div class="h-64 bg-paper-card rounded-2xl border border-ink/10"></div>
      <SkeletonLoader type="tool-grid" :count="4" />
    </div>

    <!-- Unauthenticated State -->
    <div v-else-if="!authStore.isAuthenticated" class="flex-1 flex items-center justify-center px-5 pb-20">
      <div class="song-card w-full px-6 py-10 text-center space-y-4">
        <div class="w-14 h-14 bg-rouge/10 border border-rouge/20 rounded-2xl mx-auto flex items-center justify-center">
          <User :size="28" class="text-rouge" />
        </div>
        <h2 class="text-xl font-ink font-semibold text-ink tracking-wider">未入墨境</h2>
        <p class="text-xs text-ink-soft leading-relaxed">请先登录以使用每日一签与玄学探索功能</p>
        <button
          type="button"
          @click="router.push({ name: 'Login' })"
          class="mt-2 px-8 py-2.5 bg-rouge text-white text-sm font-ink tracking-widest rounded-xl hover:bg-rouge/90 transition-colors cursor-pointer"
        >
          前往登录
        </button>
      </div>
    </div>

    <!-- Main Mobile Scroll Content (方向 A: 宋韵宣纸 · 留白画卷) -->
    <main v-else class="flex-1 overflow-y-auto no-scrollbar px-4 pt-4 pb-24 space-y-6">
      <!-- Masthead -->
      <section class="pb-4 border-b border-ink/10 space-y-1.5">
        <div class="inline-flex items-center gap-2 text-xs text-ink-soft">
          <span class="song-seal text-[10px] px-1.5 py-0.5">浮生</span>
          <span>{{ authStore.username || '墨友' }}，愿今日心境澄明</span>
        </div>
        <h1 class="text-xl font-ink font-semibold text-ink tracking-wider">
          融汇古今智慧，探索灵魂边界
        </h1>
      </section>

      <!-- Daily Omikuji Stage -->
      <section class="song-card px-4 py-5">
        <div class="flex items-center justify-between mb-4 pb-3 border-b border-ink/10">
          <h2 class="text-base font-ink font-semibold text-ink tracking-widest">每日一签</h2>
          <span class="song-seal text-[11px] px-1.5 py-0.5">签文</span>
        </div>
        <div class="w-full flex justify-center">
          <OmikujiCheckIn />
        </div>
      </section>

      <!-- Six Realms Grid -->
      <section class="space-y-3">
        <div class="flex items-baseline justify-between px-1">
          <h2 class="text-base font-ink font-semibold text-ink tracking-wider">六境探索</h2>
          <span class="text-xs text-ink-soft">择一境而入</span>
        </div>
        <NewFeatureGrid />
      </section>

      <VersionInfo />
    </main>
  </div>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { User } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import SkeletonLoader from '../components/SkeletonLoader.vue'
import OmikujiCheckIn from '../components/OmikujiCheckIn.vue'
import NewFeatureGrid from '../components/NewFeatureGrid.vue'
import VersionInfo from '../components/VersionInfo.vue'

const router = useRouter()
const authStore = useAuthStore()

onMounted(() => {
  if (authStore.isAuthenticated && !authStore.user) {
    authStore.fetchCurrentUser()
  }
})

onUnmounted(() => {
  authStore.clearError()
})
</script>
