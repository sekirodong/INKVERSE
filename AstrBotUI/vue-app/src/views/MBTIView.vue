<template>
  <div class="min-h-screen overflow-x-hidden song-canvas">
    <!-- 墨币确认对话框 -->
    <InkCoinConfirmDialog
      v-if="showInkCoinDialog && inkCoinPriceInfo"
      :is-open="showInkCoinDialog"
      :feature-key="'mbti_report'"
      :feature-name="inkCoinPriceInfo.feature_name"
      :price="inkCoinPriceInfo.price"
      :original-price="inkCoinPriceInfo.original_price"
      :current-balance="inkCoinPriceInfo.current_balance"
      :description="'MBTI深度解析档案，AI生成专属性格报告'"
      @confirm="handleInkCoinConfirm"
      @cancel="handleInkCoinCancel"
      @recharge="() => router.push('/recharge')"
    />

    <!-- Welcome Screen (方向 1: 丹青矿物 · 四象心境图谱) -->
    <div v-if="gameState === 'welcome'" class="min-h-screen flex flex-col items-center justify-center p-4 sm:p-6 relative">
      <!-- Back Button -->
      <button
        type="button"
        @click="goBack"
        class="absolute top-5 left-4 sm:top-6 sm:left-6 z-20 flex items-center gap-1.5 px-4 py-2 bg-paper-card border border-ink/15 rounded-full hover:bg-paper-muted transition-colors text-ink text-xs sm:text-sm font-ink cursor-pointer"
      >
        <ArrowLeft :size="16" />
        <span>返回</span>
      </button>

      <div class="song-card max-w-lg w-full px-6 sm:px-9 py-9 sm:py-10 text-center space-y-6">
        <div class="space-y-2.5 pb-5 border-b border-ink/10">
          <span class="song-seal text-[11px] px-2 py-0.5">四象心境</span>
          <h1 class="text-2xl sm:text-3xl font-ink font-semibold text-ink tracking-widest">
            探索你的灵魂底色
          </h1>
          <p class="text-xs sm:text-sm text-ink-soft leading-relaxed">
            共 96 道心境问询 · 约需 8 分钟 · 生成专属水墨人格档案
          </p>
        </div>

        <!-- 四象阵营色笺 -->
        <div class="grid grid-cols-2 gap-2.5 text-left">
          <div class="rounded-xl bg-paper border border-bamboo/25 px-3.5 py-2.5">
            <span class="text-[11px] font-ink font-semibold text-bamboo">青瓷 · NF</span>
            <p class="text-xs text-ink-soft mt-0.5">共情与理想主义者</p>
          </div>
          <div class="rounded-xl bg-paper border border-indigo/25 px-3.5 py-2.5">
            <span class="text-[11px] font-ink font-semibold text-indigo">黛蓝 · NT</span>
            <p class="text-xs text-ink-soft mt-0.5">洞察与理性建构者</p>
          </div>
          <div class="rounded-xl bg-paper border border-gamboge/30 px-3.5 py-2.5">
            <span class="text-[11px] font-ink font-semibold text-gamboge">藤黄 · SJ</span>
            <p class="text-xs text-ink-soft mt-0.5">沉稳与秩序守护者</p>
          </div>
          <div class="rounded-xl bg-paper border border-rouge/25 px-3.5 py-2.5">
            <span class="text-[11px] font-ink font-semibold text-rouge">朱砂 · SP</span>
            <p class="text-xs text-ink-soft mt-0.5">敏锐与自由探索者</p>
          </div>
        </div>

        <button
          type="button"
          @click="startTest"
          :disabled="loading"
          class="w-full py-3.5 px-8 text-sm sm:text-base font-ink tracking-widest text-white bg-bamboo rounded-xl hover:bg-bamboo/90 transition-colors cursor-pointer disabled:opacity-50"
        >
          <template v-if="loading">
            <Loader2 :size="18" class="animate-spin inline mr-2" />
            正在展开题卷…
          </template>
          <template v-else>
            启卷作答
          </template>
        </button>
      </div>

      <!-- Re-entry Detection Modal -->
      <transition name="fade">
        <div v-if="showReentryModal" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 backdrop-blur-sm p-4">
          <div class="song-card p-7 max-w-sm w-full text-center space-y-4">
            <span class="song-seal text-[11px] px-2 py-0.5">已成卷</span>
            <h3 class="text-lg font-ink font-semibold text-ink">你已完成过 MBTI 测试</h3>
            <p class="text-sm text-ink-muted">结果：<span class="font-ink font-semibold text-bamboo">{{ existingBadgeLabel }}</span></p>
            <p class="text-xs text-ink-soft">重新测试将覆盖原有报告</p>
            <div class="space-y-2.5 pt-2">
              <button
                type="button"
                @click="router.push('/profile')"
                class="w-full px-5 py-2.5 bg-bamboo text-white text-sm font-ink tracking-wider rounded-xl hover:bg-bamboo/90 transition-colors cursor-pointer"
              >
                前往藏经阁查看报告
              </button>
              <button
                type="button"
                @click="showReentryModal = false"
                class="w-full px-5 py-2.5 bg-paper-muted text-ink-muted text-sm rounded-xl hover:text-ink transition-colors cursor-pointer"
              >
                重新测试
              </button>
            </div>
          </div>
        </div>
      </transition>
    </div>

    <!-- Question Screen -->
    <div v-else-if="gameState === 'playing'" class="min-h-screen flex flex-col p-6 max-w-2xl mx-auto">
      <!-- Header with Back Button -->
      <div class="flex items-center justify-between mb-4">
        <button 
          @click="confirmExit"
          class="flex items-center gap-2 px-4 py-2 bg-white rounded-full shadow-md hover:shadow-lg transition-all text-gray-700 font-medium"
        >
          <ArrowLeft :size="20" />
          <span>退出测试</span>
        </button>
        <div class="text-sm text-gray-500">
          {{ currentIndex + 1 }} / {{ questions.length }}
        </div>
      </div>

      <!-- Progress Bar -->
      <div class="mb-8">
        <div class="flex justify-between text-sm text-gray-500 mb-2">
          <span>进度</span>
          <span>{{ currentIndex + 1 }} / {{ questions.length }}</span>
        </div>
        <div class="h-3 bg-gray-200 rounded-full overflow-hidden">
          <div 
            class="h-full bg-bamboo rounded-full transition-all duration-300"
            :style="{ width: `${((currentIndex + 1) / questions.length) * 100}%` }"
          ></div>
        </div>
      </div>

      <!-- Dimension Badge -->
      <div class="flex justify-center mb-6">
        <div :class="['px-4 py-2 rounded-full text-white text-sm font-medium shadow-md', dimensionColors[currentQuestion?.dimension || 'EI']]">
          📊 {{ dimensionLabels[currentQuestion?.dimension || 'EI'] }}
        </div>
      </div>

      <!-- Question Card with Slide Animation -->
      <div class="relative w-full min-h-[400px] mb-6">
        <transition :name="transitionDirection" mode="out-in">
          <div 
            :key="currentQuestion?.id || 'empty'"
            class="w-full bg-white rounded-3xl shadow-xl p-6 md:p-8"
          >
            <div class="absolute -top-4 left-1/2 transform -translate-x-1/2 song-seal text-[11px] px-3 py-1 bg-paper-card">
              QUESTION {{ currentIndex + 1 }}
            </div>
            <h2 class="text-xl md:text-2xl font-bold text-center text-gray-700 leading-snug mt-4 mb-8">
              {{ currentQuestion?.question }}
            </h2>

            <!-- 3-Level Circle Answer Options (Below Question) -->
            <div class="space-y-4">
              <!-- Option A -->
              <div class="p-4 rounded-2xl border-2 transition-all" :class="getOptionClass('A')">
                <p class="text-gray-700 font-medium text-center mb-4">{{ currentQuestion?.option_a }}</p>
                <div class="flex justify-center gap-4">
                  <button 
                    v-for="level in [1, 2, 3]" 
                    :key="`a-${level}`"
                    @click="selectAnswer('A', level)"
                    :class="[
                      'w-10 h-10 rounded-full border-2 flex items-center justify-center transition-all hover:scale-110',
                      selectedAnswer?.option === 'A' && selectedAnswer?.level === level 
                        ? 'bg-bamboo border-bamboo text-white' 
                        : 'border-ink/20 hover:border-bamboo'
                    ]"
                  >
                    <span v-if="level === 1" class="text-lg">○</span>
                    <span v-else-if="level === 2" class="text-lg">◐</span>
                    <span v-else class="text-lg">●</span>
                  </button>
                </div>
                <div class="flex justify-center gap-8 mt-2 text-xs text-gray-400">
                  <span>有点符合</span>
                  <span>比较符合</span>
                  <span>非常符合</span>
                </div>
              </div>

              <!-- Option B -->
              <div class="p-4 rounded-2xl border-2 transition-all" :class="getOptionClass('B')">
                <p class="text-gray-700 font-medium text-center mb-4">{{ currentQuestion?.option_b }}</p>
                <div class="flex justify-center gap-4">
                  <button 
                    v-for="level in [1, 2, 3]" 
                    :key="`b-${level}`"
                    @click="selectAnswer('B', level)"
                    :class="[
                      'w-10 h-10 rounded-full border-2 flex items-center justify-center transition-all hover:scale-110',
                      selectedAnswer?.option === 'B' && selectedAnswer?.level === level 
                        ? 'bg-blue-500 border-blue-500 text-white' 
                        : 'border-blue-300 hover:border-blue-500'
                    ]"
                  >
                    <span v-if="level === 1" class="text-lg">○</span>
                    <span v-else-if="level === 2" class="text-lg">◐</span>
                    <span v-else class="text-lg">●</span>
                  </button>
                </div>
                <div class="flex justify-center gap-8 mt-2 text-xs text-gray-400">
                  <span>有点符合</span>
                  <span>比较符合</span>
                  <span>非常符合</span>
                </div>
              </div>
            </div>
          </div>
        </transition>
      </div>

      <!-- Navigation -->
      <div class="flex justify-between items-center mt-4">
        <button 
          @click="prevQuestion"
          :disabled="currentIndex === 0"
          :class="['px-6 py-3 rounded-lg font-medium transition-all', currentIndex === 0 ? 'bg-gray-100 text-gray-400 cursor-not-allowed' : 'bg-gray-200 text-gray-700 hover:bg-gray-300']"
        >
          ← 上一题
        </button>
        <span class="text-sm text-gray-500">
          {{ selectedAnswer ? '已选择' : '请选择一个选项' }}
        </span>
        <div class="w-24"></div>
      </div>
    </div>

    <!-- Loading Screen -->
    <div v-else-if="gameState === 'loading'" class="min-h-screen flex items-center justify-center bg-gradient-to-br from-purple-50 to-pink-50">
      <div class="text-center">
        <div class="w-16 h-16 border-4 border-pink-400 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
        <p class="text-xl font-bold text-gray-500 animate-pulse">正在分析灵魂成分...</p>
      </div>
    </div>

    <!-- Result Screen -->
    <div v-else-if="gameState === 'result' && result" class="min-h-screen p-6 bg-gradient-to-b from-purple-50 to-white pb-20">
      <!-- Back Button (Top Left) -->
      <button 
        @click="goBack"
        class="fixed top-6 left-6 z-20 flex items-center gap-2 px-4 py-2 bg-white rounded-full shadow-md hover:shadow-lg transition-all text-gray-700 font-medium"
      >
        <ArrowLeft :size="20" />
        <span>返回</span>
      </button>

      <div class="max-w-2xl mx-auto">
        <!-- Header Card with Personality Image -->
        <div class="bg-white rounded-[40px] p-8 shadow-2xl text-center mb-10 border-4 border-white relative overflow-hidden">
          <div class="absolute top-0 left-0 w-full h-20 bg-gradient-to-b from-pink-200/20 to-transparent"></div>
          
          <!-- Personality Image (replacing avatar) -->
          <div class="relative w-48 h-48 mx-auto mb-6">
            <div class="absolute inset-0 bg-gradient-to-tr from-pink-400 to-yellow-400 rounded-full animate-pulse opacity-30 blur-xl"></div>
            <img 
              :src="`/assets/mbti/${result.type}-removebg-preview.png`" 
              :alt="result.type"
              class="w-full h-full object-contain relative z-10"
              @error="handleImageError"
            />
          </div>

          <h1 class="text-5xl font-black text-gray-800 mb-2 tracking-wide">{{ result.type }}</h1>
          <h2 class="text-2xl text-pink-500 font-bold mb-4">{{ result.details.badge }}</h2>
          <p class="text-gray-600 leading-relaxed mb-6 font-medium">{{ result.details.description }}</p>
          
          <div class="flex flex-wrap justify-center gap-2 mb-4">
            <span v-for="tag in result.details.tags" :key="tag" class="px-3 py-1 bg-purple-100 text-purple-600 rounded-full text-sm font-bold shadow-sm">
              {{ tag }}
            </span>
          </div>
        </div>

        <!-- Stats Section -->
        <div class="bg-white rounded-[30px] p-6 shadow-xl mb-8 border-2 border-purple-50">
          <h3 class="text-xl font-bold text-gray-600 mb-6 flex items-center gap-2">
            ✨ 能量对抗 (Energy Stats)
          </h3>
          
          <div v-for="dim in dimensions" :key="dim.key" class="mb-4">
            <div class="flex justify-between text-sm text-gray-500 mb-1">
              <span>{{ dim.left }}</span>
              <span>{{ dim.right }}</span>
            </div>
            <div class="h-4 bg-gray-200 rounded-full overflow-hidden flex">
              <div 
                class="h-full transition-all duration-500"
                :class="dim.leftColor"
                :style="{ width: `${(result.stats as Record<string, number>)[dim.leftKey]}%` }"
              ></div>
              <div 
                class="h-full transition-all duration-500"
                :class="dim.rightColor"
                :style="{ width: `${(result.stats as Record<string, number>)[dim.rightKey]}%` }"
              ></div>
            </div>
            <div class="flex justify-between text-xs text-gray-400 mt-1">
              <span>{{ (result.stats as Record<string, number>)[dim.leftKey] }}%</span>
              <span>{{ (result.stats as Record<string, number>)[dim.rightKey] }}%</span>
            </div>
          </div>
        </div>

        <!-- AI 五维度解读 -->
        <section class="bg-white rounded-[30px] p-6 shadow-xl mb-8 border-2 border-pink-50 relative overflow-hidden">
          <div class="flex items-center gap-2 mb-6 relative z-10">
            <div class="w-10 h-10 rounded-full bg-gradient-to-br from-purple-100 to-pink-100 flex items-center justify-center shadow-inner">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24" class="w-6 h-6 text-purple-600">
                <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"></path>
                <path d="M12 6v6l4 2"></path>
              </svg>
            </div>
            <h3 class="text-xl font-bold text-gray-800">AI 灵魂深度解读</h3>
          </div>

          <!-- AI 加载中 -->
          <div v-if="isAILoading" class="relative z-10 py-8">
            <div class="w-full h-2 bg-gray-100 rounded-full overflow-hidden mb-4">
              <div class="h-full bg-gradient-to-r from-purple-400 via-pink-400 to-purple-400 animate-[shimmer_2s_infinite] bg-[length:200%_100%]"></div>
            </div>
            <p class="text-center text-gray-500 font-medium animate-pulse">{{ aiLoadingMessages[aiLoadingMsgIdx % aiLoadingMessages.length] }}</p>
          </div>

          <!-- AI 出错 -->
          <div v-if="aiError" class="relative z-10 p-4 bg-red-50 text-red-600 rounded-2xl flex items-center gap-3 border border-red-100">
            <svg fill="none" stroke="currentColor" viewBox="0 0 24 24" class="w-6 h-6 flex-shrink-0">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="8" x2="12" y2="12"></line>
              <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
            <span>{{ aiError }}</span>
          </div>

          <!-- 加载中骨架屏（AI 完成前显示） -->
          <div v-if="isAILoading" class="relative z-10 space-y-4">
            <div v-for="dim in 5" :key="'sk'+dim" class="bg-gray-50 rounded-2xl p-5 border border-gray-100">
              <div class="flex items-center gap-3 mb-4">
                <span class="text-2xl">{{ ['🧠','💼','💑','🔋','💌'][dim-1] }}</span>
                <div class="h-6 w-48 bg-gray-200 rounded-lg animate-pulse"></div>
              </div>
              <div class="space-y-3">
                <div class="h-4 w-full bg-gray-200 rounded animate-pulse delay-100"></div>
                <div class="h-4 w-5/6 bg-gray-200 rounded animate-pulse delay-200"></div>
                <div class="h-4 w-4/6 bg-gray-200 rounded animate-pulse delay-300"></div>
              </div>
            </div>
          </div>

          <!-- AI 完成后一次性展示全部维度 -->
          <div v-if="aiDone && !aiError" class="relative z-10 space-y-6">
            <div v-for="(dim, idx) in aiDimensionCards" :key="idx" 
                 class="bg-white rounded-2xl p-6 border-2 border-purple-50 shadow-sm hover:shadow-md transition-shadow relative overflow-hidden group"
                 :style="{ animation: `fadeInUp 0.6s ease-out ${idx * 0.15}s both` }">
              <div class="absolute top-0 left-0 w-2 h-full bg-gradient-to-b from-purple-300 to-pink-300 opacity-0 group-hover:opacity-100 transition-opacity"></div>
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 rounded-xl bg-purple-50 flex items-center justify-center text-2xl group-hover:scale-110 transition-transform">
                  {{ dim.emoji }}
                </div>
                <h3 class="text-lg font-bold text-gray-800">{{ dim.title }}</h3>
              </div>
              <div class="text-gray-600 leading-relaxed whitespace-pre-line text-sm md:text-base">
                {{ dim.text }}
              </div>
            </div>
          </div>
        </section>

        <!-- Restart Button -->
        <div class="text-center">
          <button 
            @click="restartTest"
            class="px-10 py-4 text-lg font-bold text-purple-600 bg-purple-100 rounded-full hover:bg-purple-200 transition-colors"
          >
            再测一次 (Retest)
          </button>
        </div>
      </div>
    </div>

    <!-- Toast Notification -->
    <transition name="toast-fade">
      <div 
        v-if="toastMessage?.visible"
        :class="[
          'fixed top-6 right-6 z-50 px-6 py-4 rounded-lg shadow-2xl max-w-md',
          'flex items-center gap-3 backdrop-blur-sm border-2',
          toastMessage.type === 'error' ? 'bg-red-50/95 border-red-300 text-red-800' :
          toastMessage.type === 'warning' ? 'bg-yellow-50/95 border-yellow-300 text-yellow-800' :
          'bg-blue-50/95 border-blue-300 text-blue-800'
        ]"
      >
        <!-- Icon -->
        <div class="flex-shrink-0">
          <span v-if="toastMessage.type === 'error'" class="text-2xl">⚠️</span>
          <span v-else-if="toastMessage.type === 'warning'" class="text-2xl">⚡</span>
          <span v-else class="text-2xl">ℹ️</span>
        </div>
        
        <!-- Message -->
        <div class="flex-1 font-medium">
          {{ toastMessage.message }}
        </div>
        
        <!-- Close button -->
        <button 
          @click="toastMessage.visible = false"
          class="flex-shrink-0 text-gray-500 hover:text-gray-700 transition-colors"
        >
          <span class="text-xl">✕</span>
        </button>
      </div>
    </transition>

    <!-- Incomplete Submission Modal -->
    <transition name="modal-fade">
      <div 
        v-if="showIncompleteModal"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm"
        @click.self="closeIncompleteModal"
      >
        <div class="bg-white rounded-3xl shadow-2xl max-w-lg w-full p-8 relative animate-modal-bounce">
          <!-- Close button (top right) -->
          <button 
            @click="closeIncompleteModal"
            class="absolute top-4 right-4 text-gray-400 hover:text-gray-600 transition-colors"
          >
            <span class="text-2xl">✕</span>
          </button>

          <!-- Icon -->
          <div class="flex justify-center mb-4">
            <div class="w-16 h-16 bg-yellow-100 rounded-full flex items-center justify-center">
              <span class="text-4xl">⚠️</span>
            </div>
          </div>

          <!-- Title -->
          <h2 class="text-2xl font-bold text-gray-800 text-center mb-4">
            测试未完成
          </h2>

          <!-- Message -->
          <div class="text-gray-600 text-center mb-6">
            <p class="mb-2">
              您还有 <span class="font-bold text-red-500">{{ missingQuestions.length }}</span> 道题目未回答
            </p>
            <p class="text-sm text-gray-500">
              已完成：{{ Object.keys(answers).length }}/96 题
            </p>
          </div>

          <!-- Missing questions display -->
          <div class="bg-gray-50 rounded-xl p-4 mb-6 max-h-32 overflow-y-auto">
            <p class="text-sm text-gray-600 mb-2 font-medium">缺失的题目编号：</p>
            <div class="text-sm text-gray-700 leading-relaxed">
              {{ missingQuestions.length <= 20 
                ? missingQuestions.join(', ') 
                : missingQuestions.slice(0, 20).join(', ') + `... (共${missingQuestions.length}题)` 
              }}
            </div>
          </div>

          <!-- Action buttons -->
          <div class="space-y-3">
            <!-- Return to Questions button (primary) -->
            <button 
              @click="returnToFirstMissingQuestion"
              class="w-full px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-500 text-white font-bold rounded-xl hover:from-purple-600 hover:to-pink-600 transition-all shadow-lg hover:shadow-xl transform hover:scale-105"
            >
              📝 返回答题（跳转到第一题）
            </button>

            <!-- Save Progress button -->
            <button 
              @click="saveProgressToConsole"
              class="w-full px-6 py-3 bg-blue-100 text-blue-700 font-medium rounded-xl hover:bg-blue-200 transition-colors"
            >
              💾 保存进度到控制台
            </button>

            <!-- Close button -->
            <button 
              @click="closeIncompleteModal"
              class="w-full px-6 py-3 bg-gray-100 text-gray-700 font-medium rounded-xl hover:bg-gray-200 transition-colors"
            >
              关闭
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'
import { generateMBTIAIInterpretation, type MBTIAIRequest } from '../services/mbtiAIService'
import { localMBTIQuestions } from '../data/mbtiQuestions'
import { ArrowLeft } from 'lucide-vue-next'
import { useInkCoin } from '@/composables/useInkCoin'
import InkCoinConfirmDialog from '@/components/InkCoinConfirmDialog.vue'

// 定义一下 MBTIResult 接口和 ResultData，避免 TS 报错
interface MBTIStats {
  E: number; I: number; S: number; N: number;
  T: number; F: number; J: number; P: number;
}
interface MBTIResult {
  type: string;
  details: any;
  stats: MBTIStats;
  detailedDescription?: string;
}


const router = useRouter()

// 墨币系统
const { checkPrice, consumeCoins } = useInkCoin()
const showInkCoinDialog = ref(false)
const inkCoinPriceInfo = ref<any>(null)

interface Question {
  id: number
  dimension: string
  question: string
  option_a: string
  option_b: string
}

interface PersonalityDetail {
  title: string
  badge: string
  description: string
  tags: string[]
}

// State Variables
const gameState = ref<'welcome' | 'playing' | 'loading' | 'result'>('welcome')
const transitionDirection = ref('card-slide')
const loading = ref(false)
const questions = ref<Question[]>([])
const currentIndex = ref(0)
const answers = ref<Record<number, { option: 'A' | 'B', level: number }>>({})
const result = ref<MBTIResult | null>(null)
const selectedAnswer = ref<{ option: 'A' | 'B', level: number } | null>(null)
const validationError = ref<string>('')

// AI 解读状态
const isAILoading = ref(false)
const aiError = ref('')
const aiFullText = ref('')
const aiDone = ref(false)
const aiDimTexts = ref<string[]>(['', '', '', '', ''])
const aiLoadingMsgIdx = ref(0)
let aiLoadingTimer: ReturnType<typeof setInterval> | null = null

const aiLoadingMessages = [
  '正在扫描你的潜意识迷宫...',
  '计算四维度能量波模型...',
  '建立荣格心理认知侧写...',
  '生成你的灵魂成长轨迹...',
  '正在打包专属的墨墨寄语...'
]

/** 五维度卡片配置 */
const aiDimensionCards = computed(() => {
  return [
    { emoji: '🧠', title: '灵魂底色与核心驱动', text: aiDimTexts.value[0] },
    { emoji: '💼', title: '天赋优势与职场密码', text: aiDimTexts.value[1] },
    { emoji: '💑', title: '情感世界与人际关系', text: aiDimTexts.value[2] },
    { emoji: '🔋', title: '能量管理与身心平衡', text: aiDimTexts.value[3] },
    { emoji: '💌', title: '墨墨寄语', text: aiDimTexts.value[4] },
  ]
})

/** 将 AI 全文按维度标题拆分为五段 */
function parseAIDimensions(text: string): string[] {
  const results: string[] = ['', '', '', '', '']
  if (!text) return results

  const regex = /【维度[一二三四五六七八九十\d]+[：:]([^】]+)】/g
  const matches = [...text.matchAll(regex)]
  
  if (matches.length === 0) {
    // 降级：如果没匹配出，全放第一段
    results[0] = text
    return results
  }

  for (let i = 0; i < Math.min(matches.length, 5); i++) {
    const match = matches[i]
    const fullTag = match[0]
    const startIdx = (match.index ?? 0) + fullTag.length
    const endIdx = i + 1 < matches.length ? (matches[i + 1].index ?? text.length) : text.length
    results[i] = text.slice(startIdx, endIdx).trim()
  }

  return results
}

/** 启动 MBTI AI 流式解读 */
async function startAIInterpretation(finalResult: MBTIResult) {
  isAILoading.value = true
  aiDone.value = false
  aiError.value = ''
  aiFullText.value = ''
  aiDimTexts.value = ['', '', '', '', '']

  aiLoadingMsgIdx.value = 0
  aiLoadingTimer = setInterval(() => {
    aiLoadingMsgIdx.value++
  }, 3000)

  const requestData: MBTIAIRequest = {
    personality_type: finalResult.type,
    title: finalResult.details.title,
    badge: finalResult.details.badge,
    description: finalResult.details.description || '',
    tags: finalResult.details.tags,
    stats: finalResult.stats
  }

  await generateMBTIAIInterpretation(
    requestData,
    (chunk) => {
      // 累加文本
      aiFullText.value += chunk
    },
    () => {
      // 完成
      if (aiLoadingTimer) {
        clearInterval(aiLoadingTimer)
        aiLoadingTimer = null
      }
      aiDimTexts.value = parseAIDimensions(aiFullText.value)
      isAILoading.value = false
      aiDone.value = true

      // API 成功后，将完整解读保存为 soul report
      saveSoulReport(finalResult, aiFullText.value)
    },
    (err) => {
      if (aiLoadingTimer) {
        clearInterval(aiLoadingTimer)
        aiLoadingTimer = null
      }
      isAILoading.value = false
      aiError.value = err
      
      // 失败后用旧的逻辑做回调拼接以保存兜底数据
      const suggestion = getPersonalitySuggestion(finalResult.type)
      const detail = finalResult.details
      const fallbackText = `${detail?.title || finalResult.type}（${detail?.badge || ''}）\n${detail?.description || ''}\n\n${suggestion}`
      saveSoulReport(finalResult, fallbackText)
    }
  )
}

/** 存储灵魂报告内容 */
async function saveSoulReport(finalResult: MBTIResult, summaryText: string) {
  try {
    const mbtiType = finalResult.type
    const detail = finalResult.details

    await api.metaphysics.saveSoulReport('mbti', {
      report_data: {
        personality_type: mbtiType,
        stats: finalResult.stats,
        tags: detail?.tags || []
      },
      ai_summary: summaryText.slice(0, 5000), // 防止超长
      badge_label: mbtiType
    })
    console.log('[MBTI] Soul report saved successfully')
  } catch (err) {
    console.warn('[MBTI] Failed to save soul report:', err)
  }
}

// Error notification state
const errorState = ref<{
  hasError: boolean
  errorMessage: string
  errorType: 'validation' | 'storage' | 'navigation' | 'submission'
  timestamp: number
} | null>(null)

const toastMessage = ref<{
  message: string
  type: 'error' | 'warning' | 'info'
  visible: boolean
} | null>(null)

// Incomplete submission modal state
const showIncompleteModal = ref(false)
const missingQuestions = ref<number[]>([])

// Re-entry detection state
const showReentryModal = ref(false)
const existingBadgeLabel = ref('')

// Debug logging state
interface DebugLog {
  timestamp: number
  type: 'info' | 'warning' | 'error'
  operation: string
  message: string
  data?: any
}

const debugLogs = ref<DebugLog[]>([])
const MAX_DEBUG_LOGS = 100 // Limit log size to prevent memory issues

// Computed
const currentQuestion = computed(() => {
  const question = questions.value[currentIndex.value]
  
  // Fallback mechanism if currentQuestion becomes undefined
  if (!question) {
    debugLog('Navigation', `currentQuestion is undefined at index: ${currentIndex.value}`, 'error')
    
    // Try to find last valid index
    for (let i = currentIndex.value - 1; i >= 0; i--) {
      if (questions.value[i]) {
        debugLog('Navigation', `Falling back to last valid index: ${i}`, 'warning')
        currentIndex.value = i
        return questions.value[i]
      }
    }
    
    // If no valid previous question, try forward
    for (let i = currentIndex.value + 1; i < questions.value.length; i++) {
      if (questions.value[i]) {
        debugLog('Navigation', `Falling back to next valid index: ${i}`, 'warning')
        currentIndex.value = i
        return questions.value[i]
      }
    }
    
    // If still no valid question found, reset to 0
    debugLog('Navigation', 'No valid questions found, resetting to index 0', 'error')
    currentIndex.value = 0
    return questions.value[0] || null
  }
  
  return question
})

// Dimension display data
const dimensionLabels: Record<string, string> = {
  EI: '精力来源',
  SN: '信息获取', 
  TF: '决策方式',
  JP: '生活态度'
}

const dimensionColors: Record<string, string> = {
  EI: 'bg-gradient-to-r from-purple-500 to-pink-500',
  SN: 'bg-gradient-to-r from-blue-500 to-cyan-500',
  TF: 'bg-gradient-to-r from-green-500 to-teal-500',
  JP: 'bg-gradient-to-r from-orange-500 to-yellow-500'
}

const dimensions = [
  { key: 'EI', left: 'E (外向)', right: 'I (内向)', leftKey: 'E', rightKey: 'I', leftColor: 'bg-purple-400', rightColor: 'bg-pink-400' },
  { key: 'SN', left: 'S (实感)', right: 'N (直觉)', leftKey: 'S', rightKey: 'N', leftColor: 'bg-blue-400', rightColor: 'bg-cyan-400' },
  { key: 'TF', left: 'T (思维)', right: 'F (情感)', leftKey: 'T', rightKey: 'F', leftColor: 'bg-green-400', rightColor: 'bg-teal-400' },
  { key: 'JP', left: 'J (判断)', right: 'P (感知)', leftKey: 'J', rightKey: 'P', leftColor: 'bg-orange-400', rightColor: 'bg-yellow-400' }
]

// Personality details data
const personalityDetails: Record<string, PersonalityDetail> = {
  INTJ: { title: "建筑师", badge: "深空思考者 (Mastermind)", description: "你就像一座藏在云端的精密时钟塔，外表高冷神秘，内心却在不停运转着改变世界的宏大蓝图。你的思维如同激光般精准，总能穿透迷雾看到本质。", tags: ["#预言家", "#细节控", "#独立自主", "#完美主义"] },
  INTP: { title: "逻辑学家", badge: "代码诗人 (The Thinker)", description: "你的脑海里住着一个永远好奇的小宇宙！你像是不断解谜的爱丽丝，对世界的底层逻辑充满痴迷。安静的外表下，是一场永不落幕的头脑风暴。", tags: ["#脑洞黑洞", "#真理追求者", "#呆萌", "#分析帝"] },
  ENTJ: { title: "指挥官", badge: "霸气总裁 (The Boss)", description: "天生的领航员！你身上有一种令人信服的引力场，仿佛只要跟着你走，就没有攻不下的堡垒。你是行动力满分的梦想推土机，阻碍在你面前都会变成垫脚石。", tags: ["#气场全开", "#效率狂魔", "#野心家", "#天生领袖"] },
  ENTP: { title: "辩论家", badge: "捣蛋鬼天才 (Visionary)", description: "你就是那个在平静湖面上投下石子的人，喜欢挑战常规，享受思想碰撞的火花。你的灵感像爆米花一样噼里啪啦停不下来，是有趣又迷人的反派角色（褒义）！", tags: ["#杠精本精", "#创新机器", "#幽默大师", "#灵活善变"] },
  INFJ: { title: "提倡者", badge: "温柔的先知 (Mystic)", description: "你是落入凡间的天使，拥有看透人心的魔法。虽然安静，但你的内心燃烧着理想主义的火焰。你像是深夜里的灯塔，总在默默地温暖和指引着身边的人。", tags: ["#深邃灵魂", "#共情能力max", "#神秘", "#理想主义"] },
  INFP: { title: "调停者", badge: "治愈系精灵 (Dreamer)", description: "你的心里住着一片童话森林，敏感又柔软。你戴着玫瑰色的眼镜看世界，总能发现别人忽略的美好。你是散落在人间的诗句，治愈着每一个靠近你的灵魂。", tags: ["#小哭包", "#浪漫至死", "#内心戏丰富", "#善良"] },
  ENFJ: { title: "主人公", badge: "像太阳一样 (Protagonist)", description: "你就是那个永远发光发热的小太阳！你的热情能融化冰川，你天生就知道如何鼓舞人心。只要有你在的地方，就不会有冷场，大家都会不自觉地被你的温暖吸引。", tags: ["#社交C位", "#魅力满分", "#热心肠", "#天生演说家"] },
  ENFP: { title: "竞选者", badge: "快乐修勾 (Sparkly Puppy)", description: "你就像一瓶摇晃过的橘子汽水，永远充满气泡和活力！你的快乐极具传染性，脑子里装满了天马行空的奇思妙想。你是自由的灵魂，也是大家的小开心果。", tags: ["#元气满满", "#社交牛逼症", "#脑洞大开", "#热情洋溢"] },
  ISTJ: { title: "物流师", badge: "皇家卫士 (Reliable)", description: "你是世界上最让人安心的存在，像一本写满答案的百科全书。条理清晰、信守承诺是你的代名词。在这个混乱的世界里，你就是那根定海神针。", tags: ["#靠谱", "#细节控", "#行走的日程表", "#尽职尽责"] },
  ISFJ: { title: "守卫者", badge: "暖心大白 (Protector)", description: "你是最温柔的守护者，总是在默默付出，记得每个人喜好的奶茶甜度。你的爱是润物细无声的，像冬日里的暖宝宝，让人感到无比的舒适和安全。", tags: ["#贴心", "#奉献精神", "#记忆力超群", "#居家必备"] },
  ESTJ: { title: "总经理", badge: "秩序守护者 (Executive)", description: "你是行走的效率机器，混乱在你面前会自动排成整齐的队列。你喜欢掌控局势，做事雷厉风行，是团队中最坚实的后盾和最清晰的大脑。", tags: ["#执行力max", "#传统", "#硬核", "#组织能力"] },
  ESFJ: { title: "执政官", badge: "人气偶像 (Caregiver)", description: "你是社交圈里的粘合剂，哪里有你，哪里就是家。你热衷于照顾每一个人的感受，是大家公认的好妈妈好爸爸。你的热情好客简直是满级天赋！", tags: ["#人缘超好", "#八卦小能手", "#热心市民", "#合群"] },
  ISTP: { title: "鉴赏家", badge: "酷盖 (Virtuoso)", description: "人狠话不多的典型代表。你像一只冷静的猫，平时慵懒，关键时刻身手敏捷。你擅长动手解决实际问题，对机械和工具充满天赋，酷到没朋友。", tags: ["#技术流", "#随性", "#实用主义", "#神秘感"] },
  ISFP: { title: "探险家", badge: "文艺艺术家 (Artist)", description: "你是生活的美学家，用独特的视角去体验世界。你随性自由，不喜欢被定义，就像一阵抓不住的风。你的内心丰富多彩，总能创造出令人惊叹的美。", tags: ["#审美在线", "#佛系", "#温柔", "#活在当下"] },
  ESTP: { title: "企业家", badge: "冒险玩家 (Dynamo)", description: "你就是活在动作电影里的人！哪里有刺激，哪里就有你的身影。你反应极快，擅长随机应变，是解决突发麻烦的高手。活在当下是你的座右铭。", tags: ["#行动派", "#胆大包天", "#只有想不到", "#说干就干"] },
  ESFP: { title: "表演者", badge: "派对之星 (Entertainer)", description: "因为你的存在，世界变得不再无聊！你天生属于舞台，热爱聚光灯和掌声。你的笑容能点亮整个房间，是大家公认的气氛组组长，也是快乐的源泉。", tags: ["#戏精", "#乐天派", "#时尚达人", "#享受生活"] }
}

// Personality suggestions (16 types)
const personalitySuggestions: Record<string, string> = {
  INTJ: `🌟 你的优势发挥建议：
• 发挥你的战略眼光，在复杂项目中担任规划者角色
• 利用独处时间深度思考和创新
• 建立小而精的社交圈，与志同道合的人交流

💡 成长方向：
• 练习表达情感，让他人感受到你的关心
• 对不完美的结果多一些包容
• 偶尔放下效率，享受过程的乐趣`,
  INTP: `🌟 你的优势发挥建议：
• 投入你热爱的研究领域，成为专家
• 用文字记录你天才的想法
• 找到欣赏你独特思维的伙伴

💡 成长方向：
• 设定小目标，把想法落地执行
• 关注日常生活的基本事务
• 学会在适当时候表达需求`,
  ENTJ: `🌟 你的优势发挥建议：
• 在团队中发挥领导力，带领大家达成目标
• 设定宏大愿景并分解为可执行步骤
• 建立高效的工作流程

💡 成长方向：
• 倾听他人意见，尊重不同节奏
• 给予团队成员更多鼓励和肯定
• 学会适时放松，享受生活`,
  ENTP: `🌟 你的优势发挥建议：
• 参与头脑风暴和创新讨论
• 挑战传统做法，提出新方案
• 用幽默化解紧张氛围

💡 成长方向：
• 培养持续专注的能力，完成已开始的项目
• 适当控制辩论欲，照顾他人感受
• 把天马行空的想法落实为行动`,
  INFJ: `🌟 你的优势发挥建议：
• 用你的洞察力帮助他人发现潜力
• 从事有意义的事业，实现理想
• 通过写作或艺术表达内心世界

💡 成长方向：
• 学会设立健康的边界，保护自己的能量
• 不要过度牺牲自我去满足他人
• 接受现实的不完美，保持希望`,
  INFP: `🌟 你的优势发挥建议：
• 用创意和想象力打造独特作品
• 在需要共情的领域发挥价值
• 坚守内心的价值观

💡 成长方向：
• 学会面对冲突，适当表达不满
• 把梦想分解成可实现的小步骤
• 对自己多一些耐心和宽容`,
  ENFJ: `🌟 你的优势发挥建议：
• 激励和培养他人成长
• 组织有意义的社区活动
• 用你的魅力推动变革

💡 成长方向：
• 别忘了照顾自己的需求
• 接受不是所有人都能被帮助
• 学会说不，避免过度承诺`,
  ENFP: `🌟 你的优势发挥建议：
• 在创意行业发挥无限想象力
• 用热情感染他人，建立连接
• 探索新领域，保持好奇心

💡 成长方向：
• 培养坚持到底的耐力
• 关注细节和日常事务
• 在承诺前思考是否能兑现`,
  ISTJ: `🌟 你的优势发挥建议：
• 在需要精确和可靠的岗位发光
• 建立清晰的流程和标准
• 成为团队中值得信赖的支柱

💡 成长方向：
• 对新想法保持开放态度
• 偶尔打破常规，尝试新事物
• 表达情感，让他人感受到你的关心`,
  ISFJ: `🌟 你的优势发挥建议：
• 在服务和照顾他人的领域发挥价值
• 记住每个人的需求和偏好
• 创造温馨和谐的环境

💡 成长方向：
• 学会优先照顾自己的需求
• 敢于表达不同意见
• 接受改变，尝试新方式`,
  ESTJ: `🌟 你的优势发挥建议：
• 管理项目和团队，确保高效运转
• 制定规则和流程
• 坚持原则，维护秩序

💡 成长方向：
• 对不同做事方式保持包容
• 关注团队成员的情感需求
• 在效率之外，留出休息时间`,
  ESFJ: `🌟 你的优势发挥建议：
• 组织社交活动，凝聚团队
• 照顾每个人的感受和需求
• 创造积极友好的氛围

💡 成长方向：
• 学会接受批评而不太在意
• 关注自己的需求和边界
• 接受不是所有人都会喜欢你`,
  ISTP: `🌟 你的优势发挥建议：
• 解决技术和实际问题
• 在危机中保持冷静
• 动手创造和修复事物

💡 成长方向：
• 多分享你的想法和感受
• 培养长期规划的习惯
• 在关系中投入更多时间`,
  ISFP: `🌟 你的优势发挥建议：
• 用艺术和创意表达自我
• 在自然和美的环境中充电
• 用行动而非言语表达关心

💡 成长方向：
• 敢于大声说出你的需求
• 培养规划和组织能力
• 面对冲突而不是回避`,
  ESTP: `🌟 你的优势发挥建议：
• 在需要快速反应的场合发挥价值
• 用行动解决问题
• 享受当下的每一刻

💡 成长方向：
• 考虑行动的长期后果
• 倾听他人的情感需求
• 培养耐心和坚持力`,
  ESFP: `🌟 你的优势发挥建议：
• 在需要活力和创意的场合发光
• 带给他人快乐和正能量
• 用表演天赋感染观众

💡 成长方向：
• 培养专注和持续力
• 为未来做一些规划
• 在享乐之外关注责任`
}

// Methods
/**
 * Debug logging helper function
 * Logs with timestamp and operation type for comprehensive debugging
 * @param operation - The operation being performed (e.g., 'Answer Save', 'Navigation', 'Validation')
 * @param message - The log message
 * @param type - The log type ('info', 'warning', or 'error')
 * @param data - Optional additional data to log
 */
const debugLog = (operation: string, message: string, type: 'info' | 'warning' | 'error' = 'info', data?: any) => {
  const timestamp = Date.now()
  const dateStr = new Date(timestamp).toISOString()
  
  // Create log entry
  const logEntry: DebugLog = {
    timestamp,
    type,
    operation,
    message,
    data
  }
  
  // Add to debug logs array
  debugLogs.value.push(logEntry)
  
  // Trim logs if exceeding max size
  if (debugLogs.value.length > MAX_DEBUG_LOGS) {
    debugLogs.value = debugLogs.value.slice(-MAX_DEBUG_LOGS)
  }
  
  // Also log to console with formatting
  const prefix = `[MBTI ${operation}] [${dateStr}]`
  const fullMessage = data ? `${message} | Data:` : message
  
  if (type === 'error') {
    console.error(prefix, fullMessage, data || '')
  } else if (type === 'warning') {
    console.warn(prefix, fullMessage, data || '')
  } else {
    console.log(prefix, fullMessage, data || '')
  }
}

const validateQuestions = (questionsToValidate: Question[]): { isValid: boolean; errors: string[] } => {
  const errors: string[] = []
  
  debugLog('Validation', `Starting question validation, count: ${questionsToValidate.length}`, 'info')
  
  // Check for exactly 96 questions
  if (questionsToValidate.length !== 96) {
    errors.push(`Expected 96 questions, but got ${questionsToValidate.length}`)
  }
  
  // Check for valid IDs (1-96), duplicates, and required fields
  const seenIds = new Set<number>()
  const duplicateIds: number[] = []
  const invalidIds: number[] = []
  const missingFields: number[] = []
  
  questionsToValidate.forEach((q, index) => {
    // Check if ID exists and is valid
    if (q.id === undefined || q.id === null) {
      invalidIds.push(index)
      debugLog('Validation', `Question at index ${index} has undefined/null ID`, 'warning')
    } else if (typeof q.id !== 'number' || q.id < 1 || q.id > 96) {
      invalidIds.push(q.id)
      debugLog('Validation', `Question has invalid ID: ${q.id} (must be 1-96)`, 'warning')
    } else {
      // Check for duplicates
      if (seenIds.has(q.id)) {
        duplicateIds.push(q.id)
        debugLog('Validation', `Duplicate question ID found: ${q.id}`, 'warning')
      }
      seenIds.add(q.id)
    }
    
    // Check for required fields
    if (!q.dimension || !q.question || !q.option_a || !q.option_b) {
      missingFields.push(q.id || index)
      debugLog('Validation', `Question ${q.id || index} is missing required fields`, 'warning')
    }
  })
  
  if (invalidIds.length > 0) {
    errors.push(`Found ${invalidIds.length} question(s) with invalid IDs`)
  }
  
  if (duplicateIds.length > 0) {
    errors.push(`Found duplicate question IDs: ${duplicateIds.join(', ')}`)
  }
  
  if (missingFields.length > 0) {
    errors.push(`Found ${missingFields.length} question(s) with missing required fields`)
  }
  
  const isValid = errors.length === 0
  
  if (isValid) {
    debugLog('Validation', '✓ All questions validated successfully', 'info')
  } else {
    debugLog('Validation', `✗ Validation failed with ${errors.length} errors`, 'error', { errors })
  }
  
  return { isValid, errors }
}

/**
 * Show toast notification with auto-dismiss
 * Displays a temporary notification that automatically disappears after 5 seconds
 * @param message - The message to display
 * @param type - The type of notification ('error', 'warning', or 'info')
 */
const showToast = (message: string, type: 'error' | 'warning' | 'info' = 'error') => {
  debugLog('Notification', `Showing ${type} toast: ${message}`, type === 'error' ? 'error' : type === 'warning' ? 'warning' : 'info')
  
  // Set toast message and make it visible
  toastMessage.value = {
    message,
    type,
    visible: true
  }
  
  // Auto-dismiss after 5 seconds
  setTimeout(() => {
    if (toastMessage.value) {
      toastMessage.value.visible = false
      
      // Clear toast after fade-out animation (300ms)
      setTimeout(() => {
        toastMessage.value = null
      }, 300)
    }
  }, 5000)
}

// 开始测试 - 检查墨币价格
const startTest = async () => {
  // 检查墨币价格
  const priceInfo = await checkPrice('mbti_report')
  
  if (!priceInfo) {
    alert('无法获取功能价格，请稍后重试')
    return
  }
  
  // 如果是免费功能，直接开始
  if (priceInfo.is_free) {
    beginMBTITest()
    return
  }
  
  // 显示墨币确认对话框
  inkCoinPriceInfo.value = priceInfo
  showInkCoinDialog.value = true
}

// 确认消费墨币后开始测试
async function handleInkCoinConfirm() {
  if (!inkCoinPriceInfo.value) return
  
  // 消费墨币
  const result = await consumeCoins('mbti_report', {
    detail: 'MBTI深度解析档案'
  })
  
  if (!result) {
    alert('消费失败，请稍后重试')
    showInkCoinDialog.value = false
    return
  }
  
  if (!result.success) {
    alert(result.message)
    showInkCoinDialog.value = false
    return
  }
  
  // 消费成功，关闭对话框，开始测试
  showInkCoinDialog.value = false
  beginMBTITest()
}

// 取消消费
function handleInkCoinCancel() {
  showInkCoinDialog.value = false
  inkCoinPriceInfo.value = null
}

// 实际的MBTI测试逻辑(原startTest函数)
const beginMBTITest = async () => {
  loading.value = true
  validationError.value = ''
  
  debugLog('System', 'Starting MBTI test, loading questions...', 'info')
  
  try {
    // Try to load from API first
    const res = await api.metaphysics.getMBTIQuestions()
    if (res.ok && typeof res.data === 'object' && res.data !== null && 'questions' in res.data) {
      questions.value = (res.data as any).questions
      debugLog('System', 'Questions loaded from API successfully', 'info', { count: questions.value.length })
    } else {
      // Fallback to local data
      debugLog('System', 'API response invalid, using local MBTI questions data', 'warning')
      questions.value = localMBTIQuestions
    }
  } catch (err) {
    // Fallback to local data on error
    debugLog('System', 'API failed, using local MBTI questions data', 'warning', { error: err })
    questions.value = localMBTIQuestions
  } finally {
    loading.value = false
    
    // Validate questions after loading
    if (questions.value.length > 0) {
      const validation = validateQuestions(questions.value)
      
      if (!validation.isValid) {
        // Display error and prevent test start
        validationError.value = `Question data validation failed:\n${validation.errors.join('\n')}`
        debugLog('System', 'Cannot start test due to validation errors', 'error', { errors: validation.errors })
        alert(`无法开始测试，题目数据存在问题：\n\n${validation.errors.join('\n')}\n\n请刷新页面重试。`)
        return
      }
      
      // Validation passed, start the test
      debugLog('System', 'Test started successfully', 'info')
      gameState.value = 'playing'
      currentIndex.value = 0
      answers.value = {}
      selectedAnswer.value = null
    } else {
      validationError.value = 'No questions loaded'
      debugLog('System', 'No questions loaded, cannot start test', 'error')
      alert('无法加载测试题目，请刷新页面重试。')
    }
  }
}

const getOptionClass = (option: 'A' | 'B') => {
  if (selectedAnswer.value?.option === option) {
    return option === 'A' ? 'border-purple-500 bg-purple-50' : 'border-blue-500 bg-blue-50'
  }
  return 'border-gray-200 hover:border-gray-300'
}

/**
 * Safely save an answer with validation
 * Validates question ID before storing to prevent undefined keys
 * @param questionId - The question ID to validate
 * @param answer - The answer object to store
 * @returns true if save succeeded, false if validation failed
 */
const saveAnswerSafely = (questionId: number | undefined, answer: { option: 'A' | 'B', level: number }): boolean => {
  // Validate question ID is defined
  if (questionId === undefined || questionId === null) {
    debugLog('Answer Save', 'Failed to save answer: question ID is undefined or null', 'warning')
    showToast('保存答案失败：题目ID无效。请重试。', 'error')
    return false
  }
  
  // Validate question ID is a number
  if (typeof questionId !== 'number') {
    debugLog('Answer Save', `Failed to save answer: question ID is not a number: ${questionId}`, 'warning')
    showToast('保存答案失败：题目ID格式错误。请重试。', 'error')
    return false
  }
  
  // Validate question ID is in valid range [1, 96]
  if (questionId < 1 || questionId > 96) {
    debugLog('Answer Save', `Failed to save answer: question ID out of range [1, 96]: ${questionId}`, 'warning')
    showToast('保存答案失败：题目ID超出范围。请重试。', 'error')
    return false
  }
  
  // All validations passed, save the answer
  answers.value[questionId] = answer
  
  // Log success with question ID and current answer count
  const answerCount = Object.keys(answers.value).length
  debugLog('Answer Save', `✓ Answer saved for question ${questionId}. Total answers: ${answerCount}/96`, 'info', { 
    questionId, 
    answer, 
    answerCount 
  })
  
  return true
}

const selectAnswer = (option: 'A' | 'B', level: number) => {
  selectedAnswer.value = { option, level }
  const qId = currentQuestion.value?.id
  
  debugLog('Answer Save', `User selected answer for question ${qId}: ${option} (level ${level})`, 'info')
  
  // Use safe storage function with validation
  const saveSuccess = saveAnswerSafely(qId, { option, level })
  
  if (!saveSuccess) {
    debugLog('Answer Save', `Failed to save answer for question ${qId}`, 'error', { questionId: qId, option, level })
    // Keep user on current question if save fails
    return
  }
  
  // Double-verify answer was actually saved before auto-advancing
  // This prevents race condition where answer might not be in storage yet
  if (!answers.value[qId!]) {
    debugLog('Answer Save', 'Answer not found in storage after save, aborting auto-advance', 'error')
    return
  }
  
  // Answer is confirmed saved, now safe to auto-advance
  // Use setTimeout for smooth UI transition, but only after save verification
  setTimeout(() => {
    // Re-verify answer still exists before advancing (prevents race condition)
    if (!answers.value[qId!]) {
      debugLog('Answer Save', 'Answer lost between save and advance, aborting auto-advance', 'error')
      return
    }
    
    if (currentIndex.value < questions.value.length - 1) {
      const nextIndex = currentIndex.value + 1
      debugLog('Navigation', `Auto-advancing to next question, target index: ${nextIndex}`, 'info')
      
      // Use safe navigation for auto-advance
      const success = navigateToIndex(nextIndex)
      
      if (!success) {
        debugLog('Navigation', 'Auto-advance failed, staying at current question', 'error')
      }
    } else {
      debugLog('Navigation', 'Reached last question, calculating result', 'info')
      calculateResult()
    }
  }, 300)
}

/**
 * Clamp index to valid range [0, 95]
 * Ensures navigation stays within bounds
 * @param index - The index to clamp
 * @returns Clamped index within valid range
 */
const clampIndex = (index: number): number => {
  const maxIndex = questions.value.length - 1
  const clampedIndex = Math.max(0, Math.min(index, maxIndex))
  
  if (clampedIndex !== index) {
    debugLog('Navigation', `Index ${index} out of bounds, clamped to ${clampedIndex}`, 'warning')
  }
  
  return clampedIndex
}

/**
 * Safely navigate to a specific index with bounds checking
 * Validates target question exists before updating currentIndex
 * @param targetIndex - The index to navigate to
 * @returns true if navigation succeeded, false if validation failed
 */
const navigateToIndex = (targetIndex: number): boolean => {
  // Clamp index to valid range
  const clampedIndex = clampIndex(targetIndex)
  
  // Verify target question exists
  const targetQuestion = questions.value[clampedIndex]
  if (!targetQuestion) {
    debugLog('Navigation', `Cannot navigate to index ${clampedIndex}: question does not exist`, 'error')
    return false
  }
  
  // Verify question has valid ID
  if (!targetQuestion.id || targetQuestion.id < 1 || targetQuestion.id > 96) {
    debugLog('Navigation', `Cannot navigate to index ${clampedIndex}: question has invalid ID: ${targetQuestion.id}`, 'error')
    return false
  }
  
  if (clampedIndex < currentIndex.value) {
    transitionDirection.value = 'card-slide-back'
  } else if (clampedIndex > currentIndex.value) {
    transitionDirection.value = 'card-slide'
  }
  
  // Navigation is safe, update index
  currentIndex.value = clampedIndex
  
  // Update selected answer for new question
  selectedAnswer.value = answers.value[targetQuestion.id] || null
  
  // Log successful navigation
  debugLog('Navigation', `Navigated to index ${clampedIndex}, question ID ${targetQuestion.id}`, 'info', {
    index: clampedIndex,
    questionId: targetQuestion.id,
    hasAnswer: !!selectedAnswer.value
  })
  
  return true
}

const prevQuestion = () => {
  debugLog('Navigation', `Previous button clicked, current index: ${currentIndex.value}`, 'info')
  
  if (currentIndex.value > 0) {
    const targetIndex = currentIndex.value - 1
    const success = navigateToIndex(targetIndex)
    
    if (!success) {
      debugLog('Navigation', 'Failed to navigate to previous question', 'error')
      // Fallback: try to stay at current index or reset to 0
      if (!questions.value[currentIndex.value]) {
        debugLog('Navigation', 'Current question invalid, resetting to index 0', 'warning')
        navigateToIndex(0)
      }
    }
  } else {
    debugLog('Navigation', 'Already at first question, cannot go back', 'info')
  }
}

/**
 * Validate submission completeness
 * Checks if all 96 answers are present and identifies missing questions
 * @returns Object with validation status, answer count, and missing question IDs
 */
const validateSubmission = (): { isComplete: boolean; answerCount: number; missingQuestions: number[] } => {
  const answerCount = Object.keys(answers.value).length
  const missingQuestions: number[] = []
  
  debugLog('Submission', 'Starting submission validation', 'info', { answerCount })
  
  // Check each question ID from 1 to 96
  for (let i = 1; i <= 96; i++) {
    if (!answers.value[i]) {
      missingQuestions.push(i)
    }
  }
  
  const isComplete = answerCount === 96 && missingQuestions.length === 0
  
  if (isComplete) {
    debugLog('Submission', '✓ All 96 answers present, validation passed', 'info')
  } else {
    debugLog('Submission', `✗ Validation failed: ${answerCount}/96 answers, ${missingQuestions.length} missing`, 'warning', {
      answerCount,
      missingCount: missingQuestions.length,
      missingQuestions: missingQuestions.slice(0, 10) // Log first 10 for brevity
    })
  }
  
  return {
    isComplete,
    answerCount,
    missingQuestions
  }
}

const calculateResult = async () => {
  // Validate submission before calculating result
  const validation = validateSubmission()
  
  if (!validation.isComplete) {
    // Validation failed - show error modal and prevent submission
    debugLog('Submission', 'Cannot calculate result: submission incomplete', 'error', {
      answerCount: validation.answerCount,
      missingCount: validation.missingQuestions.length
    })
    
    // Store missing questions and show modal
    missingQuestions.value = validation.missingQuestions
    showIncompleteModal.value = true
    
    // Return to playing state instead of calculating result
    gameState.value = 'playing'
    return
  }
  
  // Validation passed, proceed with result calculation
  debugLog('Submission', 'Submission validation passed, calculating result...', 'info')
  gameState.value = 'loading'
  
  // Calculate scores with level weighting
  const scores = { E: 0, I: 0, S: 0, N: 0, T: 0, F: 0, J: 0, P: 0 }
  
  questions.value.forEach(q => {
    const answer = answers.value[q.id]
    if (!answer) return
    
    const weight = answer.level // 1, 2, or 3
    
    if (q.dimension === 'EI') {
      if (answer.option === 'A') scores.E += weight
      else scores.I += weight
    } else if (q.dimension === 'SN') {
      if (answer.option === 'A') scores.S += weight
      else scores.N += weight
    } else if (q.dimension === 'TF') {
      if (answer.option === 'A') scores.T += weight
      else scores.F += weight
    } else if (q.dimension === 'JP') {
      if (answer.option === 'A') scores.J += weight
      else scores.P += weight
    }
  })
  
  const mbtiType = [
    scores.E >= scores.I ? 'E' : 'I',
    scores.S >= scores.N ? 'S' : 'N',
    scores.T >= scores.F ? 'T' : 'F',
    scores.J >= scores.P ? 'J' : 'P'
  ].join('')
  
  // 准备提交到后端的答案数据（转换为简单的 A/B 格式）
  const simpleAnswers: Record<string, string> = {}
  questions.value.forEach(q => {
    const answer = answers.value[q.id]
    if (answer) {
      simpleAnswers[q.id.toString()] = answer.option
    }
  })
  
  // 只有当答案完整时才提交到后端
  if (Object.keys(simpleAnswers).length === questions.value.length) {
    try {
      const submitRes = await api.metaphysics.submitMBTI(simpleAnswers)
      if (submitRes.ok && submitRes.data) {
        console.log('MBTI 结果已保存到后端:', submitRes.data)
      }
    } catch (error) {
      console.error('保存 MBTI 结果失败:', error)
      // 即使保存失败，也继续显示结果
    }
  } else {
    console.warn(`答案不完整：${Object.keys(simpleAnswers).length}/${questions.value.length}，跳过后端保存`)
  }
  
  // 尝试从后端获取详细描述
  let detailedDescription = ''
  try {
    const response = await fetch(`/api/metaphysics/mbti/description/${mbtiType}`)
    if (response.ok) {
      const data = await response.json()
      if (data.ok && data.data?.full_description) {
        detailedDescription = data.data.full_description
      }
    }
  } catch (error) {
    console.log('获取详细描述失败，使用默认描述', error)
  }
  
  setTimeout(async () => {
    const finalResult = {
      type: mbtiType,
      details: personalityDetails[mbtiType] || { title: "探索者", badge: "独特灵魂", description: "你是独一无二的存在。", tags: ["#独特"] },
      stats: {
        E: Math.round((scores.E / (scores.E + scores.I)) * 100) || 50,
        I: Math.round((scores.I / (scores.E + scores.I)) * 100) || 50,
        S: Math.round((scores.S / (scores.S + scores.N)) * 100) || 50,
        N: Math.round((scores.N / (scores.S + scores.N)) * 100) || 50,
        T: Math.round((scores.T / (scores.T + scores.F)) * 100) || 50,
        F: Math.round((scores.F / (scores.T + scores.F)) * 100) || 50,
        J: Math.round((scores.J / (scores.J + scores.P)) * 100) || 50,
        P: Math.round((scores.P / (scores.J + scores.P)) * 100) || 50
      },
      detailedDescription: detailedDescription || undefined
    }
    result.value = finalResult
    gameState.value = 'result'

    // Initiate AI stream
    startAIInterpretation(finalResult)
  }, 1500)
}

const getPersonalitySuggestion = (type: string) => {
  // 如果有详细描述，使用详细描述
  if (result.value?.detailedDescription) {
    return result.value.detailedDescription
  }
  // 否则使用默认的简短建议
  return personalitySuggestions[type] || '探索你独特的个性，发挥你的优势！'
}

const handleImageError = (e: Event) => {
  const img = e.target as HTMLImageElement
  img.src = '/assets/mbti-icon.png'
}

const restartTest = () => {
  gameState.value = 'welcome'
  currentIndex.value = 0
  answers.value = {}
  result.value = null
  selectedAnswer.value = null
}

const goBack = () => {
  router.push({ name: 'Dashboard' })
}

/**
 * Navigate to the first missing question from the incomplete modal
 * Closes the modal and jumps to the first unanswered question
 */
const returnToFirstMissingQuestion = () => {
  if (missingQuestions.value.length > 0) {
    const firstMissingId = missingQuestions.value[0]
    
    // Find the index of the first missing question
    const targetIndex = questions.value.findIndex(q => q.id === firstMissingId)
    
    if (targetIndex !== -1) {
      debugLog('Modal', `Navigating to first missing question: ID ${firstMissingId}, index ${targetIndex}`, 'info')
      
      // Close modal
      showIncompleteModal.value = false
      
      // Navigate to the missing question
      navigateToIndex(targetIndex)
    } else {
      debugLog('Modal', `Could not find question with ID ${firstMissingId}`, 'error')
    }
  }
}

/**
 * Save current progress by logging answers to console
 * Allows user to manually inspect and recover their answers
 */
const saveProgressToConsole = () => {
  debugLog('Progress Save', 'User requested progress save to console', 'info')
  
  console.log('='.repeat(60))
  console.log('[MBTI Progress Save] Current answers:')
  console.log('='.repeat(60))
  console.log('Total answers:', Object.keys(answers.value).length)
  console.log('Answers object:', JSON.stringify(answers.value, null, 2))
  console.log('='.repeat(60))
  
  // Show toast to confirm save
  showToast('答案已保存到浏览器控制台（按F12查看）', 'info')
  
  // Keep modal open so user can still navigate to missing questions
}

/**
 * Close the incomplete submission modal
 */
const closeIncompleteModal = () => {
  debugLog('Modal', 'Incomplete submission modal closed', 'info')
  showIncompleteModal.value = false
}

const confirmExit = () => {
  if (confirm('确定要退出测试吗？当前进度将不会保存。')) {
    goBack()
  }
}

/**
 * Setup console inspection command on component mount
 * Provides window.inspectMBTIAnswers() for manual debugging
 */
onMounted(async () => {
  // Re-entry detection: check if user already has an MBTI report
  try {
    const checkRes = await api.metaphysics.checkSoulReport('mbti')
    if (checkRes.ok && typeof checkRes.data === 'object' && checkRes.data !== null && 'exists' in checkRes.data && checkRes.data.exists) {
      existingBadgeLabel.value = (checkRes.data as any).badge_label || 'MBTI'
      showReentryModal.value = true
      debugLog('System', `Re-entry detected: user has existing MBTI report (${existingBadgeLabel.value})`, 'info')
    }
  } catch (err) {
    console.log('[MBTI] Re-entry check failed (user may not be logged in)', err)
  }

  // Expose inspection function to window for console access
  (window as any).inspectMBTIAnswers = () => {
    const answerCount = Object.keys(answers.value).length
    const missingQuestions: number[] = []
    
    for (let i = 1; i <= 96; i++) {
      if (!answers.value[i]) {
        missingQuestions.push(i)
      }
    }
    
    console.log('='.repeat(80))
    console.log('MBTI ANSWERS INSPECTION')
    console.log('='.repeat(80))
    console.log('Current State:', gameState.value)
    console.log('Current Index:', currentIndex.value)
    console.log('Current Question ID:', currentQuestion.value?.id)
    console.log('Total Answers:', answerCount, '/ 96')
    console.log('Completion:', Math.round((answerCount / 96) * 100) + '%')
    console.log('Missing Questions:', missingQuestions.length)
    if (missingQuestions.length > 0 && missingQuestions.length <= 20) {
      console.log('Missing Question IDs:', missingQuestions.join(', '))
    } else if (missingQuestions.length > 20) {
      console.log('Missing Question IDs (first 20):', missingQuestions.slice(0, 20).join(', '), '...')
    }
    console.log('-'.repeat(80))
    console.log('Answers Object:', answers.value)
    console.log('-'.repeat(80))
    console.log('Debug Logs (last 20):')
    const recentLogs = debugLogs.value.slice(-20)
    recentLogs.forEach(log => {
      const dateStr = new Date(log.timestamp).toISOString()
      console.log(`[${log.type.toUpperCase()}] [${log.operation}] [${dateStr}] ${log.message}`, log.data || '')
    })
    console.log('='.repeat(80))
    
    return {
      gameState: gameState.value,
      currentIndex: currentIndex.value,
      currentQuestionId: currentQuestion.value?.id,
      answerCount,
      missingQuestions,
      answers: answers.value,
      debugLogs: debugLogs.value
    }
  }
  
  debugLog('System', 'MBTI component mounted, console command available: window.inspectMBTIAnswers()', 'info')
  console.log('%c💡 Debug Command Available', 'color: #10b981; font-size: 14px; font-weight: bold;')
  console.log('%cType window.inspectMBTIAnswers() in console to inspect current answers and debug logs', 'color: #6b7280; font-size: 12px;')
})

</script>

<style scoped>
/* Card slide animation */
.card-slide-leave-active {
  transition: all 0.4s ease-in;
}

.card-slide-leave-to {
  transform: translateX(-120%) rotate(-5deg);
  opacity: 0;
}

.card-slide-enter-active {
  transition: all 0.3s ease-out;
}

.card-slide-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

/* Backward Slide animation */
.card-slide-back-leave-active {
  transition: all 0.4s ease-in;
}

.card-slide-back-leave-to {
  transform: translateX(120%) rotate(5deg);
  opacity: 0;
}

.card-slide-back-enter-active {
  transition: all 0.3s ease-out;
}

.card-slide-back-enter-from {
  transform: translateX(-100%);
  opacity: 0;
}

/* Toast fade animation */
.toast-fade-enter-active {
  transition: all 0.3s ease-out;
}

.toast-fade-leave-active {
  transition: all 0.3s ease-in;
}

.toast-fade-enter-from {
  transform: translateY(-20px);
  opacity: 0;
}

.toast-fade-leave-to {
  transform: translateY(-20px);
  opacity: 0;
}

/* Modal fade animation */
.modal-fade-enter-active {
  transition: all 0.3s ease-out;
}

.modal-fade-leave-active {
  transition: all 0.2s ease-in;
}

.modal-fade-enter-from {
  opacity: 0;
}

.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-from .animate-modal-bounce {
  transform: scale(0.9) translateY(20px);
}

.modal-fade-leave-to .animate-modal-bounce {
  transform: scale(0.9) translateY(20px);
}

.animate-modal-bounce {
  transition: transform 0.3s ease-out;
}
</style>
