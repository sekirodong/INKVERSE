<template>
  <!-- 遮罩层 -->
  <Transition name="fade">
    <div 
      v-if="isOpen"
      class="fixed inset-0 bg-black/20 backdrop-blur-sm z-[200]"
      @click="handleClose"
    />
  </Transition>

  <!-- 通知面板 -->
  <Transition name="slide">
    <div 
      v-if="isOpen"
      class="fixed top-0 right-0 w-full sm:w-[420px] h-screen bg-[#FDFBF7] shadow-2xl z-[201] flex flex-col overflow-hidden"
    >
      <!-- Header -->
      <header class="flex items-center justify-between px-6 py-5 border-b border-gray-200/50 bg-white/50 backdrop-blur-sm">
        <div class="flex items-center gap-3">
          <button 
            v-if="selectedMessage"
            @click="handleBackToList"
            class="p-1 rounded-full hover:bg-gray-100 transition-colors -ml-2"
          >
            <ArrowLeft :stroke-width="1.5" class="w-5 h-5 text-gray-600" />
          </button>
          <Bell v-else :stroke-width="1.5" class="w-5 h-5 text-gray-800" />
          <h2 class="text-lg font-medium tracking-wide text-gray-900">
            {{ selectedMessage ? '消息详情' : '通知中心' }}
          </h2>
          <span 
            v-if="!selectedMessage && unreadCount > 0"
            class="px-2 py-0.5 bg-[#D9381E] text-white text-xs font-medium rounded-full"
          >
            {{ unreadCount }}
          </span>
        </div>
        <button 
          @click="handleClose"
          class="p-2 rounded-full hover:bg-gray-100 transition-colors"
        >
          <X :stroke-width="1.5" class="w-5 h-5 text-gray-600" />
        </button>
      </header>

      <!-- Message List -->
      <main v-if="!selectedMessage" class="flex-1 overflow-y-auto px-6 py-4">
        <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-gray-400">
          <Bell :stroke-width="1" class="w-16 h-16 mb-4 opacity-30" />
          <p class="text-sm">暂无通知</p>
        </div>
        
        <div v-else class="space-y-4">
          <article 
            v-for="message in messages"
            :key="message.id"
            @click="handleMessageClick(message)"
            class="flex gap-4 p-4 rounded-2xl hover:bg-white/60 transition-all cursor-pointer group border border-transparent hover:border-gray-200/50"
          >
            <!-- Icon -->
            <div class="w-12 h-12 rounded-full bg-white/60 border border-white/80 shadow-sm flex items-center justify-center text-gray-800 flex-shrink-0 group-hover:scale-105 transition-transform">
              <component :is="getIconComponent(message.icon)" :stroke-width="1.2" class="w-6 h-6" />
            </div>
            
            <!-- Content -->
            <div class="flex-1 min-w-0">
              <div class="flex items-start justify-between gap-2 mb-1">
                <h3 class="text-sm font-medium text-gray-900 line-clamp-1 flex items-center gap-2">
                  <span 
                    v-if="message.unread"
                    class="w-2 h-2 rounded-full bg-[#D9381E] flex-shrink-0 shadow-[0_0_4px_rgba(217,56,30,0.4)]"
                  />
                  {{ message.title }}
                </h3>
                <span class="text-xs text-gray-400 whitespace-nowrap">{{ message.time }}</span>
              </div>
              <p class="text-xs text-gray-500 line-clamp-2 leading-relaxed">
                {{ message.preview }}
              </p>
            </div>
          </article>
        </div>
      </main>

      <!-- Message Detail -->
      <main v-else class="flex-1 overflow-y-auto px-6 py-6">
        <div class="space-y-6">
          <!-- Icon and Title -->
          <div class="flex items-start gap-4">
            <div class="w-16 h-16 rounded-2xl bg-white/60 border border-white/80 shadow-sm flex items-center justify-center text-gray-800 flex-shrink-0">
              <component :is="getIconComponent(selectedMessage.icon)" :stroke-width="1.2" class="w-8 h-8" />
            </div>
            <div class="flex-1">
              <h3 class="text-xl font-medium text-gray-900 mb-2">{{ selectedMessage.title }}</h3>
              <span class="text-sm text-gray-400">{{ selectedMessage.time }}</span>
            </div>
          </div>

          <!-- Divider -->
          <div class="h-px bg-gray-200/50" />

          <!-- Content -->
          <div class="prose prose-sm max-w-none">
            <p class="text-gray-700 leading-relaxed whitespace-pre-wrap">{{ selectedMessage.content }}</p>
          </div>

          <!-- Actions -->
          <div v-if="selectedMessage.actions && selectedMessage.actions.length > 0" class="space-y-3 pt-4">
            <button 
              v-for="action in selectedMessage.actions"
              :key="action.label"
              @click="handleActionClick(action)"
              class="w-full py-3 px-4 rounded-xl font-medium transition-all"
              :class="action.primary 
                ? 'bg-[#F09199] text-white hover:bg-[#F09199]/90 shadow-sm' 
                : 'bg-white/60 text-gray-700 hover:bg-white border border-gray-200/50'"
            >
              {{ action.label }}
            </button>
          </div>
        </div>
      </main>

      <!-- Footer -->
      <footer v-if="!selectedMessage" class="px-6 py-4 border-t border-gray-200/50 bg-white/50 backdrop-blur-sm">
        <button 
          @click="handleMarkAllRead"
          class="w-full py-2.5 text-sm font-medium text-gray-600 hover:text-gray-900 transition-colors"
        >
          全部标记为已读
        </button>
      </footer>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { X, Bell, Sparkles, ScrollText, Puzzle, ArrowLeft } from 'lucide-vue-next'
import { useRouter } from 'vue-router'
import api from '../services/api'

interface MessageAction {
  label: string
  route?: string
  primary?: boolean
}

interface Message {
  id: number
  icon: string
  time: string
  title: string
  preview: string
  content: string
  unread: boolean
  created_at?: string
  actions?: MessageAction[]
}

interface Props {
  isOpen: boolean
}

const props = defineProps<Props>()
const emit = defineEmits<{
  close: []
  messageClick: [message: Message]
  unreadChange: [hasUnread: boolean]
}>()

const router = useRouter()

// 当前选中的消息
const selectedMessage = ref<Message | null>(null)

// 消息列表
const messages = ref<Message[]>([])

// 加载状态
const loading = ref(false)

// 未读消息数量
const unreadCount = computed(() => {
  return messages.value.filter(m => m.unread).length
})

// 获取图标组件
const getIconComponent = (iconName: string) => {
  const iconMap: Record<string, any> = {
    sparkles: Sparkles,
    scroll: ScrollText,
    puzzle: Puzzle,
    bell: Bell
  }
  return iconMap[iconName] || Bell
}

// 格式化时间
const formatTime = (dateStr: string) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()
  
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return '刚刚'
  if (minutes < 60) return `${minutes}分钟前`
  if (hours < 24) return `${hours}小时前`
  if (days < 7) return `${days}天前`
  
  return date.toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })
}

// 加载通知列表
const loadNotifications = async () => {
  try {
    loading.value = true
    const response = await api.notification.getList(1, 20)
    
    if (response.ok && response.data) {
      // 转换为前端消息格式
      messages.value = response.data.items.map((item: any) => ({
        id: item.id,
        icon: 'sparkles', // 默认图标
        time: formatTime(item.created_at),
        title: item.title,
        preview: item.content.substring(0, 100) + '...',
        content: item.content,
        created_at: item.created_at,
        unread: true, // 前端暂时都标记为未读，后续可以根据高水位线判断
        actions: [] // 可以根据公告类型添加操作按钮
      }))
    }
  } catch (error) {
    console.error('加载通知列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 检查未读状态
const checkUnreadStatus = async () => {
  try {
    const response = await api.notification.getUnreadStatus()
    if (response.ok && response.data) {
      const hasUnread = response.data.has_unread
      emit('unreadChange', hasUnread)
    }
  } catch (error) {
    console.error('检查未读状态失败:', error)
  }
}

// 关闭面板
const handleClose = () => {
  selectedMessage.value = null
  emit('close')
}

// 返回列表
const handleBackToList = () => {
  selectedMessage.value = null
}

// 点击消息
const handleMessageClick = (message: Message) => {
  message.unread = false
  selectedMessage.value = message
  emit('messageClick', message)
}

// 点击操作按钮
const handleActionClick = (action: MessageAction) => {
  if (action.route) {
    router.push(action.route)
    handleClose()
  }
}

// 全部标记为已读
const handleMarkAllRead = async () => {
  try {
    const response = await api.notification.markAllRead()
    if (response.ok) {
      messages.value.forEach(m => m.unread = false)
      emit('unreadChange', false)
    }
  } catch (error) {
    console.error('标记全部已读失败:', error)
  }
}

// 监听面板打开，加载数据
onMounted(() => {
  if (props.isOpen) {
    loadNotifications()
    checkUnreadStatus()
  }
})

// 监听isOpen变化
import { watch } from 'vue'
watch(() => props.isOpen, (newVal) => {
  if (newVal) {
    loadNotifications()
    checkUnreadStatus()
  }
})
</script>

<style scoped>
/* 淡入淡出动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 滑入滑出动画 */
.slide-enter-active,
.slide-leave-active {
  transition: transform 0.3s ease;
}

.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
}

/* 自定义滚动条 */
main::-webkit-scrollbar {
  width: 6px;
}

main::-webkit-scrollbar-track {
  background: transparent;
}

main::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.1);
  border-radius: 3px;
}

main::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.2);
}
</style>
