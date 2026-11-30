<template>
  <div class="relative">
    <!-- 搜索按钮 - 收缩状态 -->
    <Transition name="search-button" mode="out-in">
      <button
        v-if="!isExpanded"
        key="collapsed"
        @click="expandSearch"
        class="p-1.5 rounded-lg hover:bg-black/[0.03] transition-colors duration-300 focus:outline-none cursor-pointer z-20"
        :class="iconColor"
        aria-label="打开搜索"
      >
        <Search :size="18" stroke-width="1.5" />
      </button>

      <!-- 展开状态 - 固定在屏幕中央 -->
      <div
        v-else
        key="expanded"
        class="fixed left-1/2 -translate-x-1/2 top-4 z-[110] w-80 sm:w-96"
      >
        <!-- 光晕效果 -->
        <div class="absolute -inset-2 bg-gradient-to-r from-emerald-400/20 via-teal-200/20 to-purple-400/20 rounded-full blur-2xl mix-blend-multiply pointer-events-none opacity-80"></div>
        <div class="absolute -inset-1 bg-gradient-to-r from-emerald-300/30 to-purple-300/30 rounded-full blur-xl pointer-events-none opacity-60"></div>
        
        <!-- 搜索框 -->
        <div class="relative flex items-center w-full h-12 px-5 bg-white/40 backdrop-blur-xl border border-white/80 rounded-full shadow-[0_8px_32px_-8px_rgba(16,185,129,0.15),_0_4px_16px_-2px_rgba(0,0,0,0.08),_inset_0_1px_1px_rgba(255,255,255,0.9)] overflow-hidden">
          <!-- 内部渐变 -->
          <div class="absolute inset-0 bg-gradient-to-r from-emerald-50/40 via-transparent to-purple-50/20 pointer-events-none"></div>
          
          <Search :size="18" stroke-width="1.5" class="text-[#1A1A1A]/70 mr-3 relative z-10 shrink-0" />
          
          <div class="flex-1 relative z-10 h-full flex items-center">
            <input
              ref="searchInput"
              v-model="searchValue"
              type="text"
              placeholder="探索运势、八字或 MBTI..."
              class="w-full bg-transparent border-none outline-none text-base font-light tracking-wide text-gray-700 placeholder:text-gray-500/90"
              @keyup.enter="handleSearch"
              @keyup.esc="collapseSearch"
              @input="handleInput"
            />
          </div>

          <button 
            @click="collapseSearch"
            class="p-1.5 -mr-1 ml-2 rounded-full hover:bg-black/[0.06] transition-colors duration-300 focus:outline-none relative z-10 shrink-0"
            aria-label="关闭搜索"
          >
            <X :size="16" stroke-width="1.5" class="text-gray-400" />
          </button>
        </div>

        <!-- 智能联想下拉列表 -->
        <Transition name="suggestions">
          <div
            v-if="showSuggestions && suggestions.length > 0"
            class="absolute top-full mt-2 w-full bg-white/95 backdrop-blur-xl border border-white/80 rounded-2xl shadow-[0_8px_32px_-8px_rgba(0,0,0,0.12)] overflow-hidden z-[120]"
          >
            <div class="py-2">
              <button
                v-for="(suggestion, index) in suggestions"
                :key="index"
                @click="selectSuggestion(suggestion)"
                class="w-full px-5 py-3 text-left hover:bg-emerald-50/50 transition-colors duration-200 flex items-center gap-3 group"
              >
                <component 
                  :is="suggestion.icon" 
                  :size="18" 
                  class="text-gray-400 group-hover:text-emerald-500 transition-colors shrink-0"
                />
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-medium text-gray-700 group-hover:text-emerald-600 transition-colors truncate">
                    {{ suggestion.label }}
                  </div>
                  <div class="text-xs text-gray-400 truncate">
                    {{ suggestion.description }}
                  </div>
                </div>
                <ArrowRight :size="14" class="text-gray-300 group-hover:text-emerald-400 transition-colors shrink-0" />
              </button>
            </div>
          </div>
        </Transition>
      </div>
    </Transition>
    
    <!-- 毛玻璃遮罩层 -->
    <Transition name="overlay">
      <div
        v-if="isExpanded"
        class="fixed inset-0 bg-black/10 backdrop-blur-[2px] z-[105]"
        @click="collapseSearch"
      />
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Search, X, ArrowRight, Sparkles, Heart, Hash, Calendar, MessageCircle, Compass } from 'lucide-vue-next'

interface Props {
  isDarkTheme?: boolean
}

interface Suggestion {
  label: string
  description: string
  keywords: string[]
  route: string
  icon: any
  queryParam?: string
}

const props = withDefaults(defineProps<Props>(), {
  isDarkTheme: false
})

const router = useRouter()

const isExpanded = ref(false)
const searchValue = ref('')
const searchInput = ref<HTMLInputElement>()
const showSuggestions = ref(false)

// 功能路由映射表
const routeMap: Suggestion[] = [
  {
    label: '八字排盘',
    description: '查看命盘、流年运势',
    keywords: ['八字', '排盘', '算命', '流年', '命盘', '生辰'],
    route: '/bazi',
    icon: Calendar
  },
  {
    label: 'MBTI 灵魂骨架',
    description: '性格测试与深度解析',
    keywords: ['mbti', '性格', '测试', '16型', '人格', '心理'],
    route: '/mbti',
    icon: Sparkles
  },
  {
    label: '灵宫九数',
    description: '生命密码与数字能量',
    keywords: ['九数', '生命密码', '数字', '九宫', '能量'],
    route: '/nine-numbers',
    icon: Hash
  },
  {
    label: '桃花潭',
    description: '缘分匹配与社交',
    keywords: ['恋爱', '对象', '桃花', '交友', '缘分', '匹配', '社交'],
    route: '/peachblossom',
    icon: Heart
  },
  {
    label: '塔罗灵视',
    description: 'AETHERIA 塔罗占卜',
    keywords: ['塔罗', '占卜', '牌阵', 'tarot', '灵视'],
    route: '/tarot',
    icon: Compass
  },
  {
    label: 'AI 灵魂导师',
    description: '与 AI 深度对话',
    keywords: ['ai', '对话', '咨询', '导师', '聊天'],
    route: '/soul-colorist',
    icon: MessageCircle,
    queryParam: 'initialPrompt'
  }
]

const iconColor = computed(() => {
  return props.isDarkTheme ? 'text-white/60' : 'text-gray-400'
})

// 当前匹配的建议列表
const suggestions = computed(() => {
  if (!searchValue.value.trim()) return []
  
  const query = searchValue.value.toLowerCase().trim()
  
  return routeMap.filter(item => 
    item.keywords.some(keyword => keyword.includes(query) || query.includes(keyword))
  ).slice(0, 5) // 最多显示5个建议
})

const expandSearch = async () => {
  isExpanded.value = true
  await nextTick()
  searchInput.value?.focus()
}

const collapseSearch = () => {
  isExpanded.value = false
  searchValue.value = ''
  showSuggestions.value = false
}

const handleInput = () => {
  showSuggestions.value = searchValue.value.trim().length > 0
}

// 智能路由分发逻辑
const handleSearch = () => {
  const query = searchValue.value.trim()
  if (!query) return

  // 1. 精准功能直达 - 关键词匹配
  const matchedRoute = routeMap.find(item =>
    item.keywords.some(keyword => 
      query.includes(keyword) || keyword.includes(query)
    )
  )

  if (matchedRoute) {
    // 匹配到功能，直接跳转
    navigateToRoute(matchedRoute, query)
    return
  }

  // 2. 长句或未匹配 - AI 兜底
  // 判断是否为长句（超过10个字符或包含问号）
  if (query.length > 10 || query.includes('?') || query.includes('？')) {
    navigateToAI(query)
    return
  }

  // 3. 短句未匹配 - 也转到 AI
  navigateToAI(query)
}

// 选择联想建议
const selectSuggestion = (suggestion: Suggestion) => {
  navigateToRoute(suggestion, searchValue.value)
}

// 导航到指定路由
const navigateToRoute = (suggestion: Suggestion, query: string) => {
  collapseSearch()
  
  // 添加平滑过渡效果
  setTimeout(() => {
    if (suggestion.queryParam) {
      // 如果需要携带查询参数
      router.push({
        path: suggestion.route,
        query: { [suggestion.queryParam]: query }
      })
    } else {
      router.push(suggestion.route)
    }
  }, 200) // 200ms 延迟，配合关闭动画
}

// 导航到 AI 对话（兜底）
const navigateToAI = (query: string) => {
  collapseSearch()
  
  setTimeout(() => {
    router.push({
      path: '/soul-colorist',
      query: { initialPrompt: query }
    })
  }, 200)
}
</script>

<style scoped>
/* 搜索按钮动画 */
.search-button-enter-active,
.search-button-leave-active {
  transition: all 0.3s cubic-bezier(0.23, 1, 0.32, 1);
}

.search-button-enter-from {
  opacity: 0;
  transform: scale(0.9);
  filter: blur(4px);
}

.search-button-leave-to {
  opacity: 0;
  transform: scale(0.9);
  filter: blur(4px);
}

/* 联想列表动画 */
.suggestions-enter-active,
.suggestions-leave-active {
  transition: all 0.25s cubic-bezier(0.23, 1, 0.32, 1);
}

.suggestions-enter-from {
  opacity: 0;
  transform: translateY(-8px);
}

.suggestions-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

/* 遮罩层动画 */
.overlay-enter-active,
.overlay-leave-active {
  transition: all 0.3s ease;
}

.overlay-enter-from,
.overlay-leave-to {
  opacity: 0;
  backdrop-filter: blur(0px);
}

.overlay-enter-to,
.overlay-leave-from {
  opacity: 1;
  backdrop-filter: blur(2px);
}
</style>
