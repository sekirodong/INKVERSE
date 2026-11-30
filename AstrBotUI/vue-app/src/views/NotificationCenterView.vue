<template>
  <div class="min-h-screen bg-[#E5E5E5] flex items-center justify-center p-4 sm:p-8 font-sans antialiased">
    <!-- Phone Mockup Container -->
    <div class="relative w-full max-w-[393px] h-[852px] rounded-[3.5rem] bg-[#FDFBF7] shadow-[0_30px_60px_-15px_rgba(0,0,0,0.3)] border-[8px] border-[#E8E6E1] overflow-hidden flex flex-col">
      
      <!-- Blurred Background Image -->
      <div 
        class="absolute inset-0 bg-cover bg-center z-0 opacity-50"
        style="background-image: url('https://images.unsplash.com/photo-1604871000636-074fa5117945?q=80&w=2487&auto=format&fit=crop')"
      />
      
      <!-- Frosted Glass Overlay -->
      <div class="absolute inset-0 bg-[#FDFBF7]/70 backdrop-blur-2xl z-10" />

      <!-- Content Layer -->
      <div class="relative z-20 flex flex-col h-full">
        
        <!-- Status Bar -->
        <div class="h-12 w-full flex justify-between items-center px-7 pt-2">
          <span class="text-[13px] font-medium text-gray-800 tracking-wide">{{ currentTime }}</span>
          <div class="flex gap-1.5 items-center">
            <div class="w-4 h-3 bg-gray-800 rounded-[3px]" />
            <div class="w-3 h-3 bg-gray-800 rounded-full" />
            <div class="w-5 h-2.5 border-[1.5px] border-gray-800 rounded-[3px]" />
          </div>
        </div>

        <!-- Header Bar -->
        <header class="flex items-center justify-between px-6 py-5">
          <button 
            @click="handleClose"
            class="p-2 -ml-2 rounded-full hover:bg-black/5 transition-colors"
          >
            <X :stroke-width="1.2" class="w-6 h-6 text-gray-800" />
          </button>
          <h1 class="text-[17px] font-medium tracking-[0.15em] text-gray-900 ml-4">通知中心</h1>
          <div class="flex items-center gap-4">
            <div class="relative">
              <Bell :stroke-width="1.2" class="w-5 h-5 text-gray-800" />
              <span 
                v-if="unreadCount > 0"
                class="absolute -top-1 -right-1 w-3.5 h-3.5 bg-[#D9381E] text-white text-[9px] font-medium flex items-center justify-center rounded-full border border-[#FDFBF7]"
              >
                {{ unreadCount }}
              </span>
            </div>
            <div class="flex items-center gap-2">
              <div class="flex flex-col items-end">
                <span class="text-[10px] font-medium text-gray-800 leading-none">{{ authStore.username || 'Admin' }}</span>
                <span class="text-[8px] text-gray-500 leading-none mt-1">ID: {{ authStore.uid || '007940001001' }}</span>
              </div>
              <div class="w-7 h-7 rounded-full bg-white/50 overflow-hidden border border-white/60 shadow-[0_2px_8px_rgba(0,0,0,0.04)] flex items-center justify-center backdrop-blur-sm">
                <User :stroke-width="1.2" class="w-4 h-4 text-gray-600" />
              </div>
            </div>
          </div>
        </header>

        <!-- Message List -->
        <main class="flex-1 overflow-y-auto px-6 py-6 flex flex-col gap-10">
          <MessageItem 
            v-for="message in messages"
            :key="message.id"
            :icon="message.icon"
            :time="message.time"
            :title="message.title"
            :preview="message.preview"
            :unread="message.unread"
            @click="handleMessageClick(message)"
          />
        </main>

        <!-- Footer -->
        <footer class="py-6 flex justify-center">
          <span class="text-[9px] text-gray-400/80 font-light tracking-widest uppercase">
            v1.0.0 | {{ currentDate }}
          </span>
        </footer>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { X, Bell, User, ScrollText, Puzzle } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()

// 当前时间
const currentTime = ref('')
const currentDate = ref('')

// 消息列表
const messages = ref<any[]>([])

// 未读消息数量
const unreadCount = computed(() => {
  return messages.value.filter(m => m.unread).length
})

// 更新时间
const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  currentDate.value = now.toLocaleDateString('zh-CN', { year: 'numeric', month: '2-digit', day: '2-digit' }).replace(/\//g, '-') + ' ' + currentTime.value
}

// 格式化自研时间
const formatTimeAgo = (dateStr: string) => {
  if (!dateStr) return '刚刚'
  const date = new Date(dateStr)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMins / 60)
  const diffDays = Math.floor(diffHours / 24)

  if (diffMins < 60) return diffMins <= 0 ? '刚刚' : `${diffMins}分钟前`
  if (diffHours < 24) return `${diffHours}小时前`
  if (diffDays < 7) return `${diffDays}天前`
  return date.toLocaleDateString('zh-CN')
}

// 获取消息列表
const fetchMessages = async () => {
  try {
    // 1. 先检查未读状态从而知道哪些消息是新的
    let lastReadId = 0
    const statusRes = await api.notification.getUnreadStatus()
    if (statusRes.ok && statusRes.data) {
      lastReadId = statusRes.data.user_read_id || 0
    }

    // 2. 获取列表数据
    const res = await api.notification.getList(1, 40)
    if (res.ok && res.data) {
      messages.value = res.data.items.map((item: any) => ({
        id: item.id,
        icon: 'astryx',
        time: formatTimeAgo(item.created_at),
        title: item.title,
        preview: item.content,
        unread: item.id > lastReadId
      }))
    }
  } catch (err: any) {
    console.error("Failed to fetch notifications:", err)
  }
}

let timeInterval: number | null = null

onMounted(() => {
  updateTime()
  timeInterval = window.setInterval(updateTime, 1000)
  fetchMessages()
})

onUnmounted(() => {
  if (timeInterval) {
    clearInterval(timeInterval)
  }
})

// 关闭通知中心
const handleClose = async () => {
  try {
    if (messages.value.some(m => m.unread)) {
      await api.notification.markAllRead()
    }
  } catch (e) {
    // 忽略失败
  }
  router.back()
}

// 点击消息
const handleMessageClick = async (message: any) => {
  console.log('点击消息:', message)
  // 标记为已读
  message.unread = false
  
  // 顺便可以触发后端全量已读（因为采用高水位线）
  await api.notification.markAllRead()
  // TODO: 根据消息类型跳转到相应页面
}
</script>

<script lang="ts">
// MessageItem 组件
import { defineComponent, h } from 'vue'

export const MessageItem = defineComponent({
  name: 'MessageItem',
  props: {
    icon: {
      type: String,
      required: true
    },
    time: {
      type: String,
      required: true
    },
    title: {
      type: String,
      required: true
    },
    preview: {
      type: String,
      required: true
    },
    unread: {
      type: Boolean,
      default: false
    }
  },
  emits: ['click'],
  setup(props, { emit }) {
    const handleClick = () => {
      emit('click')
    }

    const renderIcon = () => {
      if (props.icon === 'astryx') {
        return h('svg', {
          width: '20',
          height: '20',
          viewBox: '0 0 24 24',
          fill: 'none',
          xmlns: 'http://www.w3.org/2000/svg'
        }, [
          h('path', {
            d: 'M12 2L14.5 9.5L22 12L14.5 14.5L12 22L9.5 14.5L2 12L9.5 9.5L12 2Z',
            fill: 'currentColor'
          })
        ])
      } else if (props.icon === 'scroll') {
        return h(ScrollText, { strokeWidth: 1, class: 'w-5 h-5 text-gray-800' })
      } else if (props.icon === 'puzzle') {
        return h(Puzzle, { strokeWidth: 1, class: 'w-5 h-5 text-gray-800' })
      }
      return null
    }

    return () => h('article', {
      class: 'flex flex-col gap-4 group cursor-pointer',
      onClick: handleClick
    }, [
      h('div', { class: 'flex justify-between items-center' }, [
        h('div', {
          class: 'w-10 h-10 rounded-full bg-white/40 border border-white/60 shadow-[0_2px_12px_rgba(0,0,0,0.03)] flex items-center justify-center backdrop-blur-md text-gray-800 transition-transform duration-300 group-hover:scale-105'
        }, [renderIcon()]),
        h('span', { class: 'text-[11px] text-gray-400 font-light tracking-wider' }, props.time)
      ]),
      h('div', { class: 'flex flex-col gap-1.5 pl-1' }, [
        h('div', { class: 'flex items-center gap-2.5' }, [
          props.unread
            ? h('div', { class: 'w-1.5 h-1.5 rounded-full bg-[#D9381E] shrink-0 shadow-[0_0_4px_rgba(217,56,30,0.4)]' })
            : h('div', { class: 'w-1.5 h-1.5 shrink-0' }),
          h('h3', { class: 'text-[16px] font-medium text-gray-900 tracking-wide' }, props.title)
        ]),
        h('p', { class: 'text-[13px] text-gray-500/90 font-light leading-relaxed line-clamp-1 ml-4' }, props.preview)
      ])
    ])
  }
})
</script>

<style scoped>
/* 自定义滚动条 */
main::-webkit-scrollbar {
  width: 4px;
}

main::-webkit-scrollbar-track {
  background: transparent;
}

main::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.1);
  border-radius: 2px;
}

main::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.2);
}
</style>
