<script setup lang="ts">
import { ref, onMounted, useTemplateRef, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ArrowLeft } from 'lucide-vue-next'
import SoulBackground from '../components/soul/SoulBackground.vue'
import SoulBookCover from '../components/soul/SoulBookCover.vue'
import SoulBookPage, { type Message } from '../components/soul/SoulBookPage.vue'
import { generateBoboResponse, getInitialGreeting, isLoading, WELCOME_GREETING } from '../services/geminiService'
import api from '../services/api'

interface PageContent {
  id: number
  messages: Message[]
  isFlipped: boolean
  isFilled: boolean
}

const router = useRouter()
const route = useRoute()

// 从搜索框传递的初始提示词
const initialPrompt = ref<string>('')
const hasInitialPrompt = ref(false)

// 书本状态
const isOpen = ref(false)
const pages = ref<PageContent[]>([
  { id: 0, messages: [], isFlipped: false, isFilled: false }
])
const activePageIndex = ref(0)

// 交互状态
const inputText = ref('')
const isTyping = ref(false)
const streamingText = ref('')
const isProcessing = ref(false)

// 鼠标位置（用于视差效果）
const mousePos = ref({ x: 0, y: 0 })
const containerRef = useTemplateRef<HTMLDivElement>('containerRef')

// 对话历史（用于 API 调用）
const chatHistory = ref<Array<{ role: 'user' | 'model', content: string }>>([])

// 对话存储 ID
const conversationId = ref<number | null>(null)

// 计算样式
const tiltX = computed(() => isOpen.value ? 0 : mousePos.value.y * 15)
const tiltY = computed(() => isOpen.value ? 0 : -mousePos.value.x * 15)
const bookScale = computed(() => isOpen.value ? 1 : 0.85)

// 打字效果
const typeText = async (text: string, pageIndex: number) => {
  isTyping.value = true
  streamingText.value = ''
  
  const chars = text.split('')
  let current = ''
  
  for (let i = 0; i < chars.length; i++) {
    await new Promise(resolve => setTimeout(resolve, 30 + Math.random() * 20))
    current += chars[i]
    streamingText.value = current
  }

  await new Promise(resolve => setTimeout(resolve, 500))
  
  const newMessage: Message = {
    id: Date.now().toString(),
    text: text,
    sender: 'spirit',
    timestamp: Date.now()
  }

  pages.value = pages.value.map(p => 
    p.id === pageIndex 
      ? { ...p, messages: [...p.messages, newMessage], isFilled: true } 
      : p
  )
  
  // 添加到对话历史
  chatHistory.value.push({ role: 'model', content: text })
  
  // 异步保存 AI 回复到数据库（fire-and-forget）
  if (conversationId.value) {
    api.conversation.saveMessage(conversationId.value, 'assistant', text).catch(err => {
      console.warn('保存 AI 消息失败:', err)
    })
  }
  
  isTyping.value = false
  streamingText.value = ''
}

// 触发 AI 回复
const triggerSpiritMessage = async (overrideText?: string, targetPageIndex?: number) => {
  isProcessing.value = true
  const currentPageId = targetPageIndex !== undefined ? targetPageIndex : activePageIndex.value
  
  // 如果当前页已有内容，自动翻到新页面
  const currentPage = pages.value.find(p => p.id === currentPageId)
  if (currentPage && currentPage.messages.length > 0) {
    // 标记当前页为已填充
    pages.value = pages.value.map(p => 
      p.id === currentPageId ? { ...p, isFilled: true } : p
    )
    
    // 等待一下让用户看到翻页动画准备
    await new Promise(resolve => setTimeout(resolve, 400))
    
    // 自动翻页 - 触发翻页动画
    handleManualFlip(currentPageId, 'right')
    
    // 等待翻页动画完成（1200ms 动画时长）
    await new Promise(resolve => setTimeout(resolve, 1400))
  }
  
  // 获取新的活动页面 ID（翻页后可能已改变）
  const newPageId = activePageIndex.value
  
  let textToType = overrideText

  if (!textToType) {
    const lastUserMsg = pages.value.flatMap(p => p.messages).filter(m => m.sender === 'user').pop()
    textToType = await generateBoboResponse(chatHistory.value, lastUserMsg?.text || '你好')
  }

  await typeText(textToType, newPageId)
  isProcessing.value = false
}

// 翻页处理
const handleManualFlip = (pageId: number, side: 'left' | 'right') => {
  if (isTyping.value || isProcessing.value) return

  if (side === 'left') {
    // 返回上一页
    pages.value = pages.value.map(p => p.id === pageId ? { ...p, isFlipped: false } : p)
    
    // 找到上一页并设为活动页
    const prevPageIndex = pages.value.findIndex(p => p.id === pageId) - 1
    if (prevPageIndex >= 0) {
      const prevPage = pages.value[prevPageIndex]
      // 翻回上一页的正面
      pages.value = pages.value.map(p => p.id === prevPage.id ? { ...p, isFlipped: false } : p)
      activePageIndex.value = prevPage.id
    }
  } else {
    // 翻到下一页
    const page = pages.value.find(p => p.id === pageId)
    if (page?.isFilled) {
      pages.value = pages.value.map(p => p.id === pageId ? { ...p, isFlipped: true } : p)
      
      // 如果是最后一页，创建新页
      if (pageId === pages.value.length - 1) {
        pages.value = [...pages.value, { id: pageId + 1, messages: [], isFlipped: false, isFilled: false }]
      }
      
      activePageIndex.value = pageId + 1
    }
  }
}

// 是否已开始真正的对话（用户已确认准备好）
const hasStartedConversation = ref(false)

// 用户提交消息
const handleUserSubmit = async (e: Event) => {
  e.preventDefault()
  if (!inputText.value.trim() || isProcessing.value || isTyping.value) return

  const userMsg: Message = {
    id: Date.now().toString(),
    text: inputText.value,
    sender: 'user',
    timestamp: Date.now()
  }

  pages.value = pages.value.map(p => 
    p.id === activePageIndex.value 
      ? { ...p, messages: [...p.messages, userMsg], isFilled: false }
      : p
  )
  
  // 添加到对话历史
  chatHistory.value.push({ role: 'user', content: inputText.value })
  
  // 异步保存用户消息到数据库（fire-and-forget）
  if (conversationId.value) {
    api.conversation.saveMessage(conversationId.value, 'user', inputText.value).catch(err => {
      console.warn('保存用户消息失败:', err)
    })
  }
  
  const userInput = inputText.value
  inputText.value = ''
  
  // 如果是第一次回复（对欢迎前言的确认），开始真正的 AI 对话
  if (hasShownWelcome.value && !hasStartedConversation.value) {
    hasStartedConversation.value = true
    await startAIConversation()
  } else {
    // 正常对话
    triggerSpiritMessage(undefined, activePageIndex.value)
  }
}

// 鼠标移动视差效果
const handleMouseMove = (e: MouseEvent) => {
  // 书本打开后禁用视差效果，避免干扰滚动
  if (isOpen.value) return
  
  const { clientX, clientY } = e
  const { innerWidth, innerHeight } = window
  const x = (clientX / innerWidth) * 2 - 1
  const y = (clientY / innerHeight) * 2 - 1
  mousePos.value = { x, y }
}

// 返回首页
const goBack = () => {
  router.push('/')
}

// 是否已显示欢迎前言并等待用户确认
const hasShownWelcome = ref(false)
const mbtiInfo = ref<{ type?: string, description?: string }>({})

// 打开书本时显示固定的欢迎前言
const handleOpenBook = async () => {
  isOpen.value = true
  
  // 尝试获取用户的 MBTI 结果
  try {
    const mbtiRes = await api.metaphysics.getMBTIResult()
    if (mbtiRes.ok && mbtiRes.data) {
      mbtiInfo.value = {
        type: mbtiRes.data.personality_type,
        description: mbtiRes.data.description
      }
    }
  } catch (err) {
    console.log('用户尚未进行 MBTI 测试', err)
  }
  
  // 创建对话会话
  try {
    const convRes = await api.conversation.createConversation()
    if (convRes.ok && convRes.data) {
      conversationId.value = convRes.data.conversation_id
    }
  } catch (err) {
    console.warn('创建对话会话失败，对话将不会保存:', err)
  }
  
  // 显示固定的欢迎前言
  setTimeout(() => {
    triggerSpiritMessage(WELCOME_GREETING, 0)
    hasShownWelcome.value = true
  }, 1200)
}

// 用户确认准备好后，开始 AI 对话
const startAIConversation = async () => {
  if (!hasShownWelcome.value) return
  
  try {
    // 如果有初始提示词，直接使用它作为用户的第一个问题
    if (hasInitialPrompt.value && initialPrompt.value) {
      // 自动填充用户消息
      const userMsg: Message = {
        id: Date.now().toString(),
        text: initialPrompt.value,
        sender: 'user',
        timestamp: Date.now()
      }
      
      pages.value = pages.value.map(p => 
        p.id === activePageIndex.value 
          ? { ...p, messages: [...p.messages, userMsg], isFilled: false }
          : p
      )
      
      // 添加到对话历史
      chatHistory.value.push({ role: 'user', content: initialPrompt.value })
      
      // 保存用户消息到数据库
      if (conversationId.value) {
        api.conversation.saveMessage(conversationId.value, 'user', initialPrompt.value).catch(err => {
          console.warn('保存用户消息失败:', err)
        })
      }
      
      // 清空初始提示词，避免重复使用
      hasInitialPrompt.value = false
      
      // 触发 AI 回复
      triggerSpiritMessage(undefined, activePageIndex.value)
      return
    }
    
    // 没有初始提示词，使用系统指令生成第一个问题
    const systemPrompt = getInitialGreeting(mbtiInfo.value.type, mbtiInfo.value.description)
    const aiResponse = await generateBoboResponse(chatHistory.value, systemPrompt)
    triggerSpiritMessage(aiResponse, activePageIndex.value)
  } catch (err) {
    console.error('AI 对话失败:', err)
    triggerSpiritMessage('浮生若梦，少侠。此刻有什么念头，是你最想摊开来给墨墨看的？', activePageIndex.value)
  }
}

onMounted(() => {
  window.addEventListener('mousemove', handleMouseMove)
  
  // 检查是否有初始提示词
  const prompt = route.query.initialPrompt as string
  if (prompt && prompt.trim()) {
    initialPrompt.value = prompt.trim()
    hasInitialPrompt.value = true
  }
})
</script>

<template>
  <div class="relative w-full h-screen overflow-hidden flex flex-col items-center justify-center font-sans">
    <SoulBackground />

    <!-- 返回按钮 -->
    <button 
      @click="goBack"
      class="absolute top-4 left-4 z-50 flex items-center gap-2 px-4 py-2 bg-white/60 backdrop-blur-sm rounded-full text-gray-700 hover:bg-white/80 transition-all shadow-md"
    >
      <ArrowLeft :size="18" />
      <span class="text-sm font-medium">返回</span>
    </button>

    <div 
      ref="containerRef"
      class="relative w-full max-w-4xl h-[80vh] flex items-center justify-center"
      :style="{ 
        perspective: isOpen ? 'none' : '2000px',
        pointerEvents: 'none'
      }"
    >
      <div 
        class="relative w-[90vw] md:w-[600px] h-[70vh] md:h-[700px] transition-transform duration-300 ease-out"
        :style="{
          transformStyle: isOpen ? 'flat' : 'preserve-3d',
          transform: isOpen ? 'translateZ(0)' : `rotateX(${tiltX}deg) rotateY(${tiltY}deg) scale(${bookScale})`,
          pointerEvents: 'auto',
          willChange: isOpen ? 'auto' : 'transform'
        }"
      >
        <!-- 背景阴影层 -->
        <div class="absolute top-2 left-2 w-full h-full bg-[#e8dcc5] rounded-r-lg book-thickness -z-10" style="transform: translateZ(-10px);" />
        <div class="absolute inset-0 bg-leather rounded-r-lg shadow-2xl -z-20 border-l-8 border-[#e6dcc3]" style="transform: translateZ(-20px);" />

        <!-- 书页渲染 -->
        <SoulBookPage 
          v-for="(page, index) in pages"
          :key="page.id"
          :id="page.id"
          :messages="page.messages"
          :z-index="page.isFlipped ? index : pages.length - index"
          :is-flipped="page.isFlipped"
          :is-active="page.id === activePageIndex"
          :typing-text="page.id === activePageIndex && isTyping ? streamingText : undefined"
          :can-flip-forward="page.isFilled"
          :is-filled="page.isFilled"
          @flip="(side) => handleManualFlip(page.id, side)"
        />

        <!-- 封面 -->
        <SoulBookCover 
          :is-open="isOpen" 
          @open="handleOpenBook" 
        />
      </div>
    </div>

    <!-- 输入框 -->
    <div 
      :class="[
        'fixed bottom-8 left-0 right-0 px-4 flex justify-center transition-all duration-1000 delay-500 z-50',
        isOpen ? 'translate-y-0 opacity-100' : 'translate-y-20 opacity-0 pointer-events-none'
      ]"
    >
      <form 
        @submit="handleUserSubmit"
        class="relative w-full max-w-lg"
      >
        <div class="absolute inset-0 bg-white/40 backdrop-blur-xl rounded-full shadow-lg border border-white/50" />
        <input
          type="text"
          v-model="inputText"
          :disabled="isProcessing || isTyping"
          :placeholder="isTyping ? '波波正在绘制你的灵魂...' : '向波波倾诉你的想法...'"
          class="relative w-full bg-transparent px-8 py-4 text-gray-800 placeholder-gray-500 font-medium focus:outline-none text-lg"
          style="font-family: 'Zen Kaku Gothic New', 'KaiTi', serif;"
        />
        <button 
          type="submit"
          :disabled="!inputText.trim() || isProcessing"
          class="absolute right-2 top-2 bottom-2 aspect-square rounded-full bg-white/50 hover:bg-[#d4af37] hover:text-white flex items-center justify-center transition-all disabled:opacity-30 text-[#d4af37] cursor-pointer"
        >
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" class="w-6 h-6">
            <path d="M3.478 2.405a.75.75 0 00-.926.94l2.432 7.905H13.5a.75.75 0 010 1.5H4.984l-2.432 7.905a.75.75 0 00.926.94 60.519 60.519 0 0018.445-8.986.75.75 0 000-1.218A60.517 60.517 0 003.478 2.405z" />
          </svg>
        </button>
      </form>
    </div>

    <!-- 加载状态 -->
    <div 
      v-if="isLoading"
      class="fixed bottom-28 left-1/2 -translate-x-1/2 bg-white/80 backdrop-blur-sm px-4 py-2 rounded-full text-sm text-gray-600 shadow-md"
    >
      ✨ 波波正在思考...
    </div>

    <!-- 自动翻页提示 -->
    <div 
      v-if="isProcessing && !isTyping"
      class="fixed top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-white/95 backdrop-blur-md px-10 py-6 rounded-3xl text-lg text-gray-700 shadow-2xl border-2 border-[#d4af37]/40 z-40"
    >
      <div class="flex flex-col items-center gap-4">
        <div class="flex items-center gap-3">
          <span class="text-3xl animate-bounce">📖</span>
          <span class="font-medium">墨墨正在翻开新的一页...</span>
        </div>
        <!-- 翻页动画指示器 -->
        <div class="flex gap-2">
          <div class="w-2 h-2 bg-[#d4af37] rounded-full animate-pulse" style="animation-delay: 0ms;"></div>
          <div class="w-2 h-2 bg-[#d4af37] rounded-full animate-pulse" style="animation-delay: 200ms;"></div>
          <div class="w-2 h-2 bg-[#d4af37] rounded-full animate-pulse" style="animation-delay: 400ms;"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.book-thickness {
  box-shadow: 
    1px 1px 0 #e4d5b7,
    2px 2px 0 #e4d5b7,
    3px 3px 0 #e4d5b7,
    4px 4px 0 #e4d5b7,
    5px 5px 0 #d1c0a0,
    6px 6px 0 #d1c0a0,
    7px 7px 0 #d1c0a0,
    8px 8px 0 #d1c0a0,
    9px 9px 0 #a8987d,
    10px 10px 0 #a8987d,
    11px 11px 0 #a8987d,
    12px 12px 0 #a8987d,
    12px 12px 15px rgba(0,0,0,0.3);
}

.bg-leather {
  background-color: #fdf6e3;
  background-image: url("data:image/svg+xml,%3Csvg width='100' height='100' viewBox='0 0 100 100' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100' height='100' filter='url(%23noise)' opacity='0.08'/%3E%3C/svg%3E");
}
</style>
