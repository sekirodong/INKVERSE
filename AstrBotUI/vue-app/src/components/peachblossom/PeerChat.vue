<template>
  <div class="flex flex-col h-full bg-gradient-to-b from-pink-50 to-rose-50/80 relative overflow-hidden">
    <!-- 水面波纹背景 -->
    <div class="absolute bottom-0 left-0 right-0 h-40 bg-gradient-to-t from-cyan-100/40 to-transparent pointer-events-none z-0" />
    <div class="absolute bottom-0 left-0 right-0 h-12 bg-pink-200/20 blur-md pointer-events-none z-0 animate-pulse" />

    <!-- 顶部导航栏 -->
    <div class="relative z-10 bg-white/70 backdrop-blur-md border-b border-pink-100 px-4 py-3 flex items-center gap-3 shrink-0">
      <button @click="$emit('back')" class="p-2 text-slate-500 hover:bg-slate-100 rounded-full transition-colors">
        <ChevronLeft :size="22" />
      </button>
      <img :src="avatarUrl" :alt="otherUser.username"
           class="w-10 h-10 rounded-full object-cover border-2 border-pink-200 shadow-sm" />
      <div class="flex-1 min-w-0">
        <div class="font-semibold text-slate-700 text-sm truncate">{{ otherUser.username }}</div>
        <div v-if="matchScore !== undefined || otherUser.mbti" class="flex items-center gap-2">
          <span v-if="matchScore !== undefined" class="text-[10px] text-pink-400 font-medium flex items-center gap-0.5">
            <Droplets :size="9" class="fill-pink-300" /> 契合 {{ Math.round(matchScore) }}%
          </span>
          <span v-if="otherUser.mbti" class="text-[10px] text-slate-400">{{ otherUser.mbti }}</span>
        </div>
      </div>
      <button @click="showIce = !showIce"
              class="p-1.5 rounded-full bg-pink-50 border border-pink-200 text-pink-400 transition-colors hover:bg-pink-100"
              title="破冰话题">
        <Sparkles :size="16" />
      </button>
    </div>

    <!-- 今日塔罗横幅 -->
    <div v-if="tarotCard"
         class="relative z-10 bg-gradient-to-r from-pink-100/60 to-cyan-100/60 px-4 py-2 flex items-center gap-2 text-xs text-slate-500 border-b border-pink-100/50">
      <span class="text-base">🎴</span>
      今日塔罗：<strong class="text-pink-500">{{ tarotCard }}</strong>
      <span class="text-slate-400 ml-auto text-[10px]">缘分守护中</span>
    </div>

    <!-- 破冰话题 -->
    <Transition name="slide-down">
      <div v-if="showIce" class="relative z-10 bg-white/80 backdrop-blur-sm border-b border-pink-100">
        <div class="px-4 py-3">
          <div class="text-[10px] text-pink-400 mb-2 flex items-center gap-1">
            <Sparkles :size="10" /> 推荐破冰话题
          </div>
          <div class="space-y-1.5">
            <button v-for="text in ICEBREAKERS" :key="text"
                    @click="pickIcebreaker(text)"
                    class="w-full text-left text-xs px-3 py-2 bg-pink-50/80 rounded-xl hover:bg-pink-100/80 transition-colors text-slate-600 border border-pink-100/50">
              {{ text }}
            </button>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 消息列表 -->
    <div ref="listRef" class="relative z-10 flex-1 overflow-y-auto px-4 py-4 space-y-1">
      <div v-if="loading" class="flex justify-center items-center h-full">
        <div class="w-6 h-6 border-2 border-pink-300 border-t-transparent rounded-full animate-spin" />
      </div>
      <div v-else-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-slate-400 gap-3">
        <div class="text-4xl">🌸</div>
        <p class="text-sm font-serif">缘分已系，说一声"你好"吧</p>
      </div>
      <template v-else>
        <div v-for="msg in messages" :key="msg.id">
          <!-- 系统消息 -->
          <div v-if="msg.msg_type === 'system'" class="flex justify-center my-2">
            <span class="text-[10px] text-pink-400/80 bg-pink-50 px-3 py-0.5 rounded-full border border-pink-100">{{ msg.content }}</span>
          </div>
          <!-- 气泡 -->
          <div v-else class="flex items-end gap-2 mb-3"
               :class="msg.sender_id === myUserId ? 'flex-row-reverse' : 'flex-row'">
            <div v-if="msg.sender_id !== myUserId"
                 class="w-8 h-8 rounded-full overflow-hidden border border-pink-200 flex-shrink-0 shadow-sm">
              <img :src="avatarUrl" class="w-full h-full object-cover" />
            </div>
            <div class="flex flex-col gap-0.5 max-w-[72%]"
                 :class="msg.sender_id === myUserId ? 'items-end' : 'items-start'">
              <div class="px-4 py-2.5 text-sm leading-relaxed shadow-sm"
                   :class="msg.sender_id === myUserId
                     ? 'bg-gradient-to-br from-pink-200 to-rose-200 text-slate-800 rounded-2xl rounded-tr-sm'
                     : 'bg-gradient-to-br from-cyan-50 to-teal-50 text-slate-800 rounded-2xl rounded-tl-sm border border-cyan-100'">
                {{ msg.content }}
              </div>
              <span class="text-[9px] text-slate-400">{{ formatTime(msg.created_at) }}</span>
            </div>
          </div>
        </div>
      </template>
      <div ref="bottomRef" />
    </div>

    <!-- 命运纸船区 -->
    <div class="relative z-10 flex justify-center py-2 bg-white/60 border-t border-pink-50">
      <Transition name="boat-sail">
        <button v-if="!boatSent" @click="sendBoat"
                class="flex items-center gap-2 px-4 py-1.5 bg-pink-50 border border-pink-200 rounded-full text-xs text-pink-500 shadow-sm hover:bg-pink-100 transition-colors active:scale-95">
          <span>⛵</span> 消耗10墨水币发送命运纸船
        </button>
        <div v-else class="text-xl animate-[sail_1.5s_ease-out_forwards]">⛵</div>
      </Transition>
    </div>

    <!-- 输入框 -->
    <div class="relative z-10 bg-white/80 backdrop-blur-md border-t border-pink-100 px-4 py-3 flex items-center gap-3 pb-6">
      <input v-model="input" @keydown="onKeyDown"
             placeholder="在水面上写下你的心声..."
             class="flex-1 bg-slate-50 border border-slate-200 rounded-full px-4 py-2.5 text-sm focus:outline-none focus:border-pink-300 focus:ring-1 focus:ring-pink-200 transition-all" />
      <button @click="sendText" :disabled="!input.trim() || sending"
              class="w-11 h-11 rounded-full flex items-center justify-center transition-all active:scale-95"
              :class="input.trim() && !sending
                ? 'bg-gradient-to-r from-pink-300 to-rose-300 text-white shadow-md hover:shadow-lg'
                : 'bg-gray-200 text-gray-400'">
        <Send :size="16" class="ml-0.5" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { ChevronLeft, Send, Sparkles, Droplets } from 'lucide-vue-next'
import api from '../../services/api'

interface OtherUser { id: number; username: string; uid?: string; avatar?: string; mbti?: string }
interface PeerMsg { id: number; conversation_id: number; sender_id: number; content: string; msg_type: string; is_read: boolean; created_at: string }

const props = defineProps<{
  convId: number
  myUserId: number
  otherUser: OtherUser
  matchScore?: number
  tarotCard?: string
}>()
defineEmits<{ back: [] }>()

const messages = ref<PeerMsg[]>([])
const input = ref('')
const sending = ref(false)
const loading = ref(true)
const showIce = ref(false)
const boatSent = ref(false)
const bottomRef = ref<HTMLDivElement>()
let poller: ReturnType<typeof setInterval> | null = null

const ICEBREAKERS = [
  '你最近在看什么书或剧？',
  '如果命运是一条河，你会顺流还是逆流？',
  '你有什么从小到大一直保持的习惯吗？',
  '最近让你感到幸福的一件小事是什么？',
  '在宁静的午后，你更愿意听雨还是看云？',
]

const avatarUrl = computed(() => props.otherUser.avatar || `https://picsum.photos/seed/${props.otherUser.id}/200`)

function formatTime(iso: string) {
  return new Date(iso).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

async function loadMessages() {
  try {
    const res = await api.peerChat.getMessages(props.convId) as any
    if (res.ok) messages.value = res.data.messages ?? []
  } finally {
    loading.value = false
  }
  await api.peerChat.markRead(props.convId)
  scrollBottom()
}

async function poll() {
  const res = await api.peerChat.getMessages(props.convId) as any
  if (res.ok) {
    const fresh = res.data.messages ?? []
    if (fresh.length !== messages.value.length || fresh[fresh.length - 1]?.id !== messages.value[messages.value.length - 1]?.id) { messages.value = fresh; scrollBottom() }
  }
}

function scrollBottom() {
  nextTick(() => bottomRef.value?.scrollIntoView({ behavior: 'smooth' }))
}

async function sendText() {
  const text = input.value.trim()
  if (!text || sending.value) return
  sending.value = true
  input.value = ''
  const res = await api.peerChat.sendMessage(props.convId, text) as any
  if (res.ok) { messages.value.push(res.data.message); scrollBottom() }
  sending.value = false
}

async function sendBoat() {
  boatSent.value = true
  const res = await api.peerChat.sendMessage(props.convId, '✨ 收到了一只命运纸船') as any
  setTimeout(() => {
    if (res?.ok) { messages.value.push(res.data.message); scrollBottom() }
    boatSent.value = false
  }, 1800)
}

function pickIcebreaker(text: string) {
  showIce.value = false
  input.value = text
}

function onKeyDown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendText() }
}

onMounted(() => { loadMessages(); poller = setInterval(poll, 4000) })
onUnmounted(() => { if (poller) clearInterval(poller) })
</script>

<style scoped>
.slide-down-enter-active, .slide-down-leave-active { transition: all 0.25s ease; }
.slide-down-enter-from, .slide-down-leave-to { opacity: 0; transform: translateY(-8px); }

.boat-sail-leave-active { transition: all 1.5s ease-out; }
.boat-sail-leave-to { transform: translateX(120px) translateY(-10px); opacity: 0; }

@keyframes sail {
  0%   { transform: translateX(0) translateY(0); opacity: 1; }
  100% { transform: translateX(160px) translateY(-8px); opacity: 0; }
}
</style>
