<template>
  <div class="relative flex items-center justify-center">
    <Transition name="search" mode="out-in">
      <!-- 收缩状态 -->
      <button
        v-if="!isExpanded"
        key="collapsed"
        @click="expandSearch"
        class="p-1.5 rounded-lg hover:bg-black/[0.03] transition-colors duration-500 focus:outline-none cursor-pointer z-20"
        :class="iconColor"
        aria-label="打开搜索"
      >
        <Search :size="18" stroke-width="1.5" />
      </button>

      <!-- 展开状态 - 固定在导航栏中央 -->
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
      </div>
    </Transition>
    
    <!-- 遮罩层 - 点击关闭搜索框 -->
    <Transition name="fade">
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
import { Search, X } from 'lucide-vue-next'

interface Props {
  isDarkTheme?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  isDarkTheme: false
})

const emit = defineEmits<{
  search: [query: string]
}>()

const isExpanded = ref(false)
const searchValue = ref('')
const searchInput = ref<HTMLInputElement>()

const iconColor = computed(() => {
  return props.isDarkTheme ? 'text-white/60' : 'text-gray-400'
})

const expandSearch = async () => {
  isExpanded.value = true
  await nextTick()
  searchInput.value?.focus()
}

const collapseSearch = () => {
  isExpanded.value = false
  searchValue.value = ''
}

const handleSearch = () => {
  if (searchValue.value.trim()) {
    emit('search', searchValue.value.trim())
    collapseSearch()
  }
}
</script>

<style scoped>
.search-enter-active,
.search-leave-active {
  transition: all 0.4s cubic-bezier(0.23, 1, 0.32, 1);
}

.search-enter-from {
  opacity: 0;
  transform: scale(0.9);
  filter: blur(4px);
}

.search-leave-to {
  opacity: 0;
  transform: scale(0.9);
  filter: blur(4px);
}

.search-enter-to,
.search-leave-from {
  opacity: 1;
  transform: scale(1);
  filter: blur(0px);
}

/* 遮罩层动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.fade-enter-to,
.fade-leave-from {
  opacity: 1;
}
</style>