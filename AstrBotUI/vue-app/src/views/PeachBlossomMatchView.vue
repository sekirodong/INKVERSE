<template>
  <div class="relative w-full min-h-screen song-canvas flex flex-col">
    <!-- 全屏聊天覆盖层 -->
    <Transition name="slide-up">
      <div v-if="activeChatConvId !== null" class="fixed inset-0 z-50 bg-paper safe-area-top safe-area-bottom">
        <PeerChat
          v-if="activeChatUser"
          :conv-id="activeChatConvId"
          :my-user-id="myUserId"
          :other-user="activeChatUser"
          :match-score="activeChatScore"
          :tarot-card="activeChatTarot"
          @back="closeChat"
        />
      </div>
    </Transition>

    <!-- 顶部导航栏（自带返回，消除原有 96px 空白） -->
    <header class="sticky top-0 z-30 bg-paper/92 backdrop-blur-md border-b border-ink/10 safe-area-top">
      <div class="max-w-xl mx-auto px-4 h-14 flex items-center justify-between gap-3">
        <button
          type="button"
          @click="router.push('/peachblossom')"
          class="inline-flex items-center gap-1.5 text-xs sm:text-sm text-ink-muted hover:text-ink transition-colors cursor-pointer py-1.5 pr-2"
          aria-label="返回桃花谭"
        >
          <ArrowLeft :size="16" />
          <span class="font-ink">返回</span>
        </button>

        <div class="flex items-center gap-2">
          <span class="song-seal text-[10px] px-1.5 py-0.5">桃花</span>
          <h1 class="text-base sm:text-lg font-ink font-semibold text-ink tracking-widest">桃花谭</h1>
        </div>

        <button
          type="button"
          @click="router.push('/dashboard')"
          class="text-xs text-ink-soft hover:text-ink transition-colors cursor-pointer py-1.5 pl-2"
        >
          回首页
        </button>
      </div>
    </header>

    <!-- 主内容 -->
    <main class="relative z-10 flex-1 max-w-xl w-full mx-auto px-4 pt-4 pb-10 flex flex-col gap-4">
      <!-- 子标签切换 -->
      <div class="grid grid-cols-2 gap-1.5 bg-paper-muted/90 border border-ink/10 p-1 rounded-xl">
        <button
          type="button"
          @click="tab = 'discover'"
          class="py-2 rounded-lg text-xs sm:text-sm font-ink tracking-wider transition-all cursor-pointer"
          :class="tab === 'discover'
            ? 'bg-paper-card text-ink font-semibold border border-ink/10 shadow-sm'
            : 'text-ink-soft hover:text-ink'"
        >
          发现缘分
        </button>
        <button
          type="button"
          @click="tab = 'chat'"
          class="py-2 rounded-lg text-xs sm:text-sm font-ink tracking-wider transition-all cursor-pointer relative"
          :class="tab === 'chat'
            ? 'bg-paper-card text-ink font-semibold border border-ink/10 shadow-sm'
            : 'text-ink-soft hover:text-ink'"
        >
          悄悄话
          <span
            v-if="totalUnread > 0"
            class="ml-1.5 inline-flex items-center justify-center min-w-[18px] h-[18px] px-1 bg-rouge text-white text-[10px] rounded-full"
          >
            {{ totalUnread > 9 ? '9+' : totalUnread }}
          </span>
        </button>
      </div>

      <!-- 双向结缘提示条（不再自动跳过匹配卡片） -->
      <Transition name="fade">
        <div
          v-if="mutualMatchedUser"
          class="song-card px-4 py-3.5 border-rouge/30 bg-rouge/5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
        >
          <div class="space-y-0.5">
            <p class="text-sm font-ink font-semibold text-rouge">
              双向结缘 · 你与 {{ mutualMatchedUser.username }} 互相心仪
            </p>
            <p class="text-xs text-ink-muted">现在即可开启私语，共叙一段缘分</p>
          </div>
          <div class="flex items-center gap-2 self-end sm:self-center">
            <button
              type="button"
              @click="openMutualChat"
              class="px-3.5 py-1.5 rounded-lg bg-rouge text-white text-xs font-ink tracking-wider cursor-pointer hover:bg-rouge/90"
            >
              开启私语
            </button>
            <button
              type="button"
              @click="dismissMutual"
              class="px-3 py-1.5 rounded-lg border border-ink/15 text-xs text-ink-muted cursor-pointer hover:text-ink"
            >
              继续看下一位
            </button>
          </div>
        </div>
      </Transition>

      <!-- ── 发现缘分 Tab ── -->
      <div v-if="tab === 'discover'" class="flex-1 flex flex-col">
        <!-- 加载中 -->
        <div v-if="matchLoading" class="flex flex-col items-center justify-center py-20 gap-3">
          <div class="w-8 h-8 border-2 border-ink/15 border-t-bamboo rounded-full animate-spin" />
          <p class="text-xs text-ink-soft font-ink tracking-widest">正在推算本周同频缘分…</p>
        </div>

        <!-- 资料不完整提示 -->
        <div v-else-if="profileIncomplete" class="song-card px-6 py-12 text-center space-y-4">
          <span class="song-seal text-xs px-2 py-1">未成卷</span>
          <p class="text-sm text-ink-muted font-ink">完善桃花谭问心卷与地球档案后，即可开启每周缘分推算</p>
          <button
            type="button"
            @click="router.push('/peachblossom')"
            class="px-6 py-2.5 bg-rouge text-white rounded-xl text-sm font-ink tracking-widest hover:bg-rouge/90 transition-colors cursor-pointer"
          >
            去完善档案
          </button>
        </div>

        <!-- 网络/接口错误 -->
        <div v-else-if="matchError" class="song-card px-6 py-12 text-center space-y-4">
          <p class="text-sm text-rouge">{{ matchError }}</p>
          <button
            type="button"
            @click="loadMatches"
            class="px-6 py-2 border border-ink/15 text-ink rounded-xl text-xs font-ink hover:bg-paper-muted cursor-pointer"
          >
            重新加载
          </button>
        </div>

        <!-- 本周已耗尽 -->
        <div
          v-else-if="matches.length === 0 || currentIdx >= matches.length"
          class="song-card px-6 py-12 text-center space-y-4"
        >
          <span class="song-seal text-xs px-2 py-1">待续</span>
          <p class="text-sm text-ink-muted font-ink">本周缘分已阅毕，下周再续新章</p>
          <button
            type="button"
            @click="loadMatches"
            class="px-6 py-2 border border-bamboo/40 text-bamboo rounded-xl text-xs font-ink hover:bg-bamboo/10 transition-colors cursor-pointer"
          >
            刷新看看
          </button>
        </div>

        <!-- 匹配卡片 -->
        <div v-else class="flex flex-col items-center gap-4">
          <div class="flex gap-1.5">
            <div
              v-for="(_, i) in matches"
              :key="i"
              class="rounded-full transition-all duration-300"
              :class="i === currentIdx ? 'w-5 h-1.5 bg-rouge' : 'w-1.5 h-1.5 bg-ink/15'"
            />
          </div>

          <Transition name="card-water" mode="out-in">
            <MatchResultCard
              v-if="currentMatch"
              :key="currentMatch.user_id"
              :match="currentMatch"
              :is-mutual="currentMatch.is_mutual"
              @like="handleLike"
              @pass="handlePass"
              @chat="handleOpenChat"
            />
          </Transition>

          <p class="text-xs text-ink-soft font-ink">{{ currentIdx + 1 }} / {{ matches.length }}</p>
        </div>
      </div>

      <!-- ── 悄悄话 Tab ── -->
      <div v-if="tab === 'chat'" class="flex-1">
        <div v-if="convLoading" class="flex justify-center items-center py-16">
          <div class="w-6 h-6 border-2 border-ink/15 border-t-bamboo rounded-full animate-spin" />
        </div>
        <div v-else-if="conversations.length === 0" class="song-card px-6 py-14 text-center space-y-2">
          <p class="text-sm font-ink text-ink-muted">尚无私语往来</p>
          <p class="text-xs text-ink-soft">先在「发现缘分」中结识同频墨友吧</p>
        </div>
        <div v-else class="space-y-2.5">
          <button
            v-for="conv in conversations"
            :key="conv.id"
            type="button"
            @click="openConversation(conv)"
            class="song-card song-card-interactive w-full flex items-center gap-3.5 px-4 py-3.5 cursor-pointer text-left"
          >
            <div class="w-11 h-11 rounded-xl bg-paper-muted border border-ink/10 flex items-center justify-center font-ink font-semibold text-ink flex-shrink-0">
              {{ convName(conv).slice(0, 1) }}
            </div>
            <div class="flex-1 min-w-0">
              <div class="flex items-center justify-between mb-0.5">
                <span class="font-ink font-semibold text-sm text-ink truncate">{{ convName(conv) }}</span>
                <span class="text-[11px] text-ink-soft shrink-0 ml-2">{{ convTime(conv) }}</span>
              </div>
              <span class="text-xs text-ink-soft truncate block">{{ convLastMessage(conv) }}</span>
            </div>
            <div
              v-if="convUnread(conv) > 0"
              class="min-w-[20px] h-5 px-1.5 bg-rouge text-white text-[10px] rounded-full flex items-center justify-center shrink-0"
            >
              {{ convUnread(conv) > 9 ? '9+' : convUnread(conv) }}
            </div>
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'
import MatchResultCard from '../components/peachblossom/MatchResultCard.vue'
import PeerChat from '../components/peachblossom/PeerChat.vue'
import api from '../services/api'
import { useAuthStore } from '../stores/auth'

type Tab = 'discover' | 'chat'

const router = useRouter()
const authStore = useAuthStore()
const tab = ref<Tab>('discover')

const myUserId = computed(() => authStore.userId ?? 0)

// ── Match ─────────────────────────────────────────────────────────
const matches = ref<any[]>([])
const currentIdx = ref(0)
const matchLoading = ref(true)
const profileIncomplete = ref(false)
const matchError = ref('')
const mutualMatchedUser = ref<{ userId: number; username: string } | null>(null)
const currentMatch = computed(() => matches.value[currentIdx.value] ?? null)

async function loadMatches() {
  matchLoading.value = true
  profileIncomplete.value = false
  matchError.value = ''
  currentIdx.value = 0
  try {
    const res = (await api.matching.getWeeklyMatches(5)) as any
    if (res.ok) {
      matches.value = res.data?.matches ?? []
    } else if (
      res.error_code === 'INCOMPLETE_PROFILE' ||
      res.error?.includes('档案') ||
      res.error?.includes('profile')
    ) {
      profileIncomplete.value = true
    } else {
      matchError.value = res.error || res.message || '加载缘分列表失败'
    }
  } catch (err: any) {
    const msg = String(err?.message || '')
    if (msg.includes('档案') || msg.includes('profile') || msg.includes('INCOMPLETE_PROFILE')) {
      profileIncomplete.value = true
    } else {
      matchError.value = msg || '网络异常，请稍后重试'
    }
  } finally {
    matchLoading.value = false
  }
}

async function handleLike(userId: number) {
  try {
    const res = (await api.matching.recordAction(userId, 'like')) as any
    if (res.ok && res.data?.is_mutual) {
      const idx = matches.value.findIndex((m: any) => m.user_id === userId)
      if (idx !== -1) {
        matches.value[idx].is_mutual = true
        mutualMatchedUser.value = {
          userId,
          username: matches.value[idx].username || '墨友',
        }
        return // Keep card visible so user can open chat immediately
      }
    }
  } catch (err) {
    console.error('[PeachBlossomMatch] Like error:', err)
  }
  advance()
}

function openMutualChat() {
  if (!mutualMatchedUser.value) return
  const uid = mutualMatchedUser.value.userId
  mutualMatchedUser.value = null
  handleOpenChat(uid)
}

function dismissMutual() {
  mutualMatchedUser.value = null
  advance()
}

function handlePass(userId: number) {
  mutualMatchedUser.value = null
  api.matching.recordAction(userId, 'pass').catch(() => {})
  advance()
}

function advance() {
  if (currentIdx.value < matches.value.length - 1) currentIdx.value++
  else currentIdx.value = matches.value.length
}

// ── Chat ─────────────────────────────────────────────────────────
const conversations = ref<any[]>([])
const convLoading = ref(false)
let convPoller: ReturnType<typeof setInterval> | null = null

const totalUnread = computed(() =>
  conversations.value.reduce((s: number, c: any) => s + convUnread(c), 0)
)

function convUnread(conv: any): number {
  if (typeof conv.unread === 'number') return conv.unread
  if (!myUserId.value) return 0
  return conv.user_a_id === myUserId.value ? (conv.unread_a ?? 0) : (conv.unread_b ?? 0)
}

function convName(conv: any): string {
  if (conv.other_user?.username) return conv.other_user.username
  if (!myUserId.value) return '墨友'
  return myUserId.value === conv.user_a_id
    ? (conv.user_b_name ?? '墨友')
    : (conv.user_a_name ?? '墨友')
}

function convLastMessage(conv: any): string {
  if (!conv.last_message) return '开始一段私语吧'
  if (typeof conv.last_message === 'string') return conv.last_message
  return conv.last_message.content || '开始一段私语吧'
}

function convTime(conv: any): string {
  const ts = conv.last_message?.created_at || conv.updated_at
  if (!ts) return ''
  return new Date(ts).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

async function loadConversations() {
  convLoading.value = conversations.value.length === 0
  try {
    const res = (await api.peerChat.listConversations()) as any
    if (res.ok) conversations.value = res.data?.conversations ?? []
  } finally {
    convLoading.value = false
  }
}

// ── Chat Overlay ──────────────────────────────────────────────────
const activeChatConvId = ref<number | null>(null)
const activeChatUser = ref<any>(null)
const activeChatScore = ref<number | undefined>(undefined)
const activeChatTarot = ref<string | undefined>(undefined)

function openConversation(conv: any) {
  const otherId =
    conv.other_user?.id ?? (myUserId.value === conv.user_a_id ? conv.user_b_id : conv.user_a_id)
  activeChatUser.value = {
    id: otherId,
    username: convName(conv),
    avatar: conv.other_user?.avatar || conv.other_avatar,
    mbti: conv.other_user?.mbti || conv.other_mbti,
  }
  activeChatConvId.value = conv.id
  activeChatScore.value = conv.match_score
  activeChatTarot.value = conv.tarot_card
}

async function handleOpenChat(userId: number) {
  const res = (await api.peerChat.getOrCreateConversation(userId)) as any
  if (res.ok) {
    const conv = res.data.conversation
    const match = matches.value.find((m: any) => m.user_id === userId)
    activeChatUser.value = {
      id: userId,
      username: match?.username ?? '墨友',
      avatar: match?.avatar,
      mbti: match?.mbti,
    }
    activeChatConvId.value = conv.id
    activeChatScore.value = match?.score?.total
    activeChatTarot.value = match?.score?.detail?.metaphysics?.tarot_card
  }
}

function closeChat() {
  activeChatConvId.value = null
  activeChatUser.value = null
  loadConversations()
}

onMounted(() => {
  loadMatches()
  loadConversations()
  convPoller = setInterval(loadConversations, 10000)
})
onUnmounted(() => {
  if (convPoller) clearInterval(convPoller)
})
</script>

<style scoped>
.slide-up-enter-active,
.slide-up-leave-active {
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.slide-up-enter-from,
.slide-up-leave-to {
  transform: translateY(100%);
}

.card-water-enter-active,
.card-water-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.card-water-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.card-water-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
