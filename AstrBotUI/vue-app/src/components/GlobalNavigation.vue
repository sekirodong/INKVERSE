<template>
  <header
    v-if="shouldShowNav"
    class="fixed top-0 left-0 right-0 z-[100] transition-colors duration-300 safe-area-top border-b"
    :class="headerClasses"
  >
    <div class="max-w-[1320px] mx-auto px-4 sm:px-6 lg:px-8 h-16 sm:h-[68px] flex items-center justify-between gap-3">
      <!-- Brand Anchor -->
      <button
        type="button"
        @click="router.push('/dashboard')"
        class="flex items-center gap-2.5 flex-shrink-0 group cursor-pointer rounded-lg py-1 pr-2 focus-visible:outline-none"
        aria-label="返回墨见浮生首页"
      >
        <NavMascot
          size="small"
          eyelid-top="53.7%"
          eyelid-left="50.1%"
          eyelid-width="46.5px"
          eyelid-height="14px"
          eyelid-gap="11px"
          single-eyelid-width="66.5px"
          class="scale-90 sm:scale-95"
        />
        <div class="flex items-center gap-2">
          <span
            class="song-seal text-[11px] px-1.5 py-1 font-semibold hidden sm:inline-flex"
            aria-hidden="true"
          >
            墨
          </span>
          <div class="flex flex-col text-left leading-none">
            <span class="text-lg sm:text-xl font-ink font-semibold tracking-wider transition-colors" :class="logoColor">
              墨见浮生
            </span>
            <span class="text-[10px] tracking-[0.18em] mt-0.5 hidden md:block" :class="subtextColor">
              Astryx
            </span>
          </div>
        </div>
      </button>

      <!-- Desktop Navigation -->
      <nav
        v-if="!isMobile"
        aria-label="主导航"
        class="hidden sm:flex items-center gap-1 md:gap-2 lg:gap-4 flex-1 justify-center"
      >
        <button
          v-for="item in navItems"
          :key="item.id"
          type="button"
          :disabled="!item.route"
          @click="item.route && router.push(item.route)"
          class="relative px-3 py-2 text-sm font-ink tracking-wider transition-colors rounded-lg"
          :class="[
            getNavLinkClass(item),
            item.route ? 'cursor-pointer' : 'cursor-not-allowed opacity-50',
          ]"
        >
          <span>{{ item.label }}</span>
          <span
            v-if="isNavItemActive(item)"
            class="absolute left-3 right-3 bottom-0.5 h-[2px] rounded-full bg-rouge"
            aria-hidden="true"
          />
        </button>
      </nav>

      <!-- Right Utility Actions -->
      <div class="flex items-center gap-2 sm:gap-3 flex-shrink-0">
        <!-- 墨币入口 (宋韵藤黄印笺) -->
        <button
          v-if="authStore.isAuthenticated"
          type="button"
          @click="router.push('/recharge')"
          class="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs sm:text-sm font-medium transition-all cursor-pointer border"
          :class="isDarkTheme
            ? 'bg-amber-400/15 text-amber-200 border-amber-300/30 hover:bg-amber-400/25'
            : 'bg-gamboge/10 text-ink border-gamboge/35 hover:bg-gamboge/20'"
          title="获取墨币"
        >
          <Coins :size="15" class="text-gamboge" />
          <span class="hidden sm:inline font-ink tracking-wide">墨币</span>
        </button>

        <GlobalSearch :is-dark-theme="isDarkTheme" />

        <button
          type="button"
          @click="handleNotificationClick"
          class="relative cursor-pointer p-2 rounded-lg transition-colors"
          :class="isDarkTheme ? 'hover:bg-white/10' : 'hover:bg-ink/5'"
          title="通知中心"
          aria-label="打开通知中心"
        >
          <Bell :size="18" :class="iconColor" class="transition-colors" />
          <span
            v-if="hasUnreadNotifications"
            class="absolute top-1.5 right-1.5 w-2 h-2 bg-rouge rounded-full"
            aria-label="有未读通知"
          />
        </button>

        <!-- User Identity -->
        <div class="flex items-center gap-2 group relative">
          <div
            class="w-8 h-8 rounded-full border flex items-center justify-center text-xs font-ink font-semibold flex-shrink-0 transition-colors"
            :class="avatarClasses"
          >
            {{ (authStore.username || '墨').slice(0, 1) }}
          </div>
          <div class="hidden md:flex flex-col leading-tight">
            <span class="text-xs font-medium truncate max-w-[90px]" :class="textColor">
              {{ authStore.username || '墨友' }}
            </span>
            <span class="text-[10px] font-mono truncate max-w-[90px]" :class="subtextColor">
              {{ authStore.uid || '-' }}
            </span>
          </div>

          <!-- Hover Profile Popover -->
          <div
            class="absolute top-full mt-2 right-0 px-4 py-3 rounded-xl shadow-lg border opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-10 min-w-[200px]"
            :class="tooltipClasses"
          >
            <div class="text-xs space-y-1.5">
              <div class="flex justify-between gap-4">
                <span :class="subtextColor">墨友编号</span>
                <span class="font-mono font-medium truncate" :class="textColor">{{ authStore.uid }}</span>
              </div>
              <div class="flex justify-between gap-4">
                <span :class="subtextColor">邮箱</span>
                <span class="truncate max-w-[140px]" :class="textColor">{{ authStore.email }}</span>
              </div>
              <div class="flex justify-between gap-4">
                <span :class="subtextColor">验证状态</span>
                <span :class="authStore.isVerified ? 'text-bamboo font-medium' : subtextColor">
                  {{ authStore.isVerified ? '已验证' : '未验证' }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <button
          type="button"
          @click="handleLogout"
          :disabled="authStore.loading"
          class="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium border transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
          :class="isDarkTheme
            ? 'border-white/20 text-white/80 hover:border-rouge hover:text-white hover:bg-rouge/20'
            : 'border-ink/15 text-ink-muted hover:border-rouge/40 hover:text-rouge hover:bg-rouge/5'"
          title="退出登录"
          aria-label="退出登录"
        >
          <LogOut v-if="!authStore.loading" :size="14" />
          <Loader2 v-else :size="14" class="animate-spin" />
          <span v-if="!authStore.loading" class="hidden sm:inline">登出</span>
        </button>
      </div>
    </div>
  </header>

  <!-- Bottom Navigation Bar for Mobile -->
  <nav
    v-if="isMobile && shouldShowNav"
    aria-label="移动端底部导航"
    class="fixed bottom-0 left-0 right-0 z-[100] grid grid-cols-4 px-2 py-2 border-t safe-area-bottom backdrop-blur-md transition-colors duration-300"
    :class="isDarkTheme
      ? 'bg-slate-900/95 border-white/10'
      : 'bg-paper/95 border-ink/10'"
  >
    <button
      v-for="item in mobileNavItems"
      :key="item.id"
      type="button"
      @click="item.route && router.push(item.route)"
      class="flex flex-col items-center justify-center gap-1 py-1 cursor-pointer rounded-lg transition-colors"
      :class="getNavLinkClass(item)"
    >
      <component :is="item.icon" :size="18" :stroke-width="1.6" />
      <span class="text-[11px] font-ink tracking-wider">{{ item.label }}</span>
    </button>
  </nav>

  <!-- 通知面板 -->
  <NotificationPanel
    :is-open="isNotificationPanelOpen"
    @close="handleCloseNotificationPanel"
    @message-click="handleNotificationMessageClick"
    @unread-change="handleUnreadChange"
  />
</template>

<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Bell, LogOut, Loader2, Coins, Compass, Sparkles, Heart, BookOpen } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import { useDevice } from '../composables/useDevice'
import NavMascot from './NavMascot.vue'
import GlobalSearch from './GlobalSearch.vue'
import NotificationPanel from './NotificationPanel.vue'
import api from '../services/api'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const { isMobile } = useDevice()

const navItems = [
  { id: 'home', label: '首页', route: '/dashboard', icon: Compass },
  { id: 'tools', label: '灵机阁', route: '/lingji', icon: Sparkles },
  { id: 'community', label: '雅集', route: null, icon: BookOpen },
  { id: 'match', label: '桃花潭', route: '/peachblossom', icon: Heart },
  { id: 'profile', label: '藏经阁', route: '/profile', icon: BookOpen },
]

const mobileNavItems = navItems.filter((item) => !!item.route)

// 定义需要显示导航栏的主界面路由
const mainRoutes = ['/', '/dashboard', '/lingji', '/peachblossom', '/profile']

const shouldShowNav = computed(() => {
  return mainRoutes.includes(route.path)
})

const isDarkTheme = computed(() => {
  return route.path === '/lingji' || route.path.startsWith('/lingji/')
})

const headerClasses = computed(() => {
  return isDarkTheme.value
    ? 'bg-slate-950/80 backdrop-blur-md border-white/10'
    : 'bg-paper/90 backdrop-blur-md border-ink/10'
})

const logoColor = computed(() => {
  return isDarkTheme.value ? 'text-white' : 'text-ink'
})

const textColor = computed(() => {
  return isDarkTheme.value ? 'text-white' : 'text-ink'
})

const subtextColor = computed(() => {
  return isDarkTheme.value ? 'text-white/55' : 'text-ink-soft'
})

const iconColor = computed(() => {
  return isDarkTheme.value ? 'text-white/75' : 'text-ink-muted'
})

const avatarClasses = computed(() => {
  return isDarkTheme.value
    ? 'bg-white/10 border-white/20 text-white'
    : 'bg-paper-muted border-ink/15 text-ink'
})

const tooltipClasses = computed(() => {
  return isDarkTheme.value
    ? 'bg-slate-900/95 backdrop-blur-sm border-white/15'
    : 'bg-paper-card/98 backdrop-blur-sm border-ink/10'
})

function isNavItemActive(item: { id: string; route: string | null }) {
  return (
    (item.id === 'home' && (route.path === '/' || route.path === '/dashboard')) ||
    (item.id === 'tools' && route.path === '/lingji') ||
    (item.id === 'match' && route.path === '/peachblossom') ||
    (item.id === 'profile' && route.path === '/profile')
  )
}

function getNavLinkClass(item: { id: string; route: string | null }) {
  if (isNavItemActive(item)) {
    return isDarkTheme.value ? 'text-rose-300 font-semibold' : 'text-rouge font-semibold'
  }
  if (!item.route) {
    return isDarkTheme.value ? 'text-white/35' : 'text-ink-soft'
  }
  return isDarkTheme.value
    ? 'text-white/80 hover:text-white'
    : 'text-ink-muted hover:text-ink'
}

const handleLogout = async () => {
  try {
    await authStore.logout()
    router.push({ name: 'Login' })
  } catch (error) {
    console.error('登出失败:', error)
    router.push({ name: 'Login' })
  }
}

const hasUnreadNotifications = ref(false)
const isNotificationPanelOpen = ref(false)

const checkUnreadStatus = async () => {
  try {
    const response = await api.notification.getUnreadStatus()
    if (response.ok && response.data) {
      hasUnreadNotifications.value = response.data.has_unread
    }
  } catch (error) {
    console.error('检查未读状态失败:', error)
  }
}

onMounted(() => {
  if (authStore.isAuthenticated) {
    checkUnreadStatus()
  }
})

const handleNotificationClick = () => {
  isNotificationPanelOpen.value = true
}

const handleCloseNotificationPanel = () => {
  isNotificationPanelOpen.value = false
}

const handleUnreadChange = (hasUnread: boolean) => {
  hasUnreadNotifications.value = hasUnread
}

const handleNotificationMessageClick = (message: any) => {
  console.log('点击通知消息:', message)
}
</script>

<style scoped>
header {
  pointer-events: auto;
}
</style>
