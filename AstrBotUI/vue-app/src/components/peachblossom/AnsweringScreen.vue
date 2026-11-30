<template>
  <div class="relative z-10 w-full max-w-lg mx-auto px-4 pt-2 pb-10 flex flex-col gap-5 answering-screen">
    <!-- Phase Header & Progress (Normal Flow — Zero Overlap) -->
    <div class="song-card px-5 py-4 space-y-3">
      <div class="flex items-center justify-between gap-2">
        <div class="flex items-center gap-2">
          <span class="song-seal text-[10px] px-1.5 py-0.5">卷{{ phaseIndex + 1 }}</span>
          <span class="text-sm font-ink font-semibold text-ink tracking-wider">{{ currentPhase?.title }}</span>
        </div>
        <span class="text-xs font-mono text-ink-soft">{{ globalIndex + 1 }} / {{ totalQuestions }}</span>
      </div>

      <div class="relative w-full h-1.5 bg-paper-muted rounded-full overflow-hidden">
        <div
          class="h-full bg-rouge rounded-full transition-all duration-300"
          :style="{ width: ((globalIndex + 1) / totalQuestions * 100) + '%' }"
        />
      </div>
    </div>

    <!-- Phase Completion Popup -->
    <Transition name="popup-fade">
      <div v-if="showPhasePopup" class="fixed inset-0 z-50 flex items-center justify-center bg-ink/45 backdrop-blur-sm p-5">
        <div class="song-card p-7 max-w-sm w-full text-center space-y-4">
          <span class="song-seal text-xs px-2 py-0.5">一卷功成</span>

          <!-- 墨币奖励提示 -->
          <div v-if="lastCoinsGranted > 0" class="py-1.5 px-3.5 rounded-full bg-gamboge/15 border border-gamboge/35 inline-flex items-center gap-1.5">
            <span class="text-xs font-semibold text-gamboge">+{{ lastCoinsGranted }} 墨币已到账</span>
          </div>

          <p class="text-sm text-ink-muted leading-relaxed font-ink">{{ currentPhase?.completionPopup.text }}</p>

          <div v-if="isSavingStage" class="flex items-center justify-center gap-2 py-2.5">
            <div class="w-4 h-4 border-2 border-ink/15 border-t-bamboo rounded-full animate-spin"></div>
            <span class="text-xs text-ink-soft">正在归档本卷进度…</span>
          </div>
          <button
            v-else
            type="button"
            @click="advancePhase"
            class="w-full py-3 bg-rouge text-white rounded-xl text-sm font-ink tracking-widest hover:bg-rouge/90 transition-colors cursor-pointer"
          >
            {{ currentPhase?.completionPopup.buttonText }}
          </button>
        </div>
      </div>
    </Transition>

    <!-- Question Card (Normal Flow — Never Collides with Header or Back Button) -->
    <Transition name="card-slide" mode="out-in">
      <div
        v-if="currentQuestion && !showPhasePopup"
        :key="currentQuestion.id"
        class="song-card w-full px-5 sm:px-7 py-6 sm:py-7 flex flex-col items-center text-center"
      >
        <div class="mb-3">
          <span class="text-[11px] px-2.5 py-1 bg-bamboo/10 text-bamboo border border-bamboo/25 rounded-full font-ink">
            {{ currentQuestion.tag }}
          </span>
        </div>

        <h2 class="text-base sm:text-lg font-ink font-medium text-ink mb-6 leading-relaxed">
          {{ currentQuestion.scenario }}
        </h2>

        <!-- Binary Choice -->
        <div v-if="currentQuestion.type === 'binary'" class="flex flex-col gap-3 w-full">
          <button
            v-for="opt in currentQuestion.options"
            :key="opt.key"
            type="button"
            @click="selectOption(opt.key)"
            class="w-full py-3.5 px-4 rounded-xl bg-paper border border-ink/15 hover:border-rouge hover:bg-rouge/5 text-ink text-xs sm:text-sm text-left transition-colors cursor-pointer flex items-start gap-2.5"
          >
            <span class="font-ink font-semibold text-rouge flex-shrink-0">{{ opt.key }}.</span>
            <span class="leading-relaxed">{{ opt.text }}</span>
          </button>
        </div>

        <!-- Multiple Choice -->
        <div v-else-if="currentQuestion.type === 'multiple'" class="flex flex-col gap-2.5 w-full">
          <button
            v-for="opt in currentQuestion.options"
            :key="opt.key"
            type="button"
            @click="selectOption(opt.key)"
            class="w-full py-3 px-4 rounded-xl bg-paper border border-ink/15 hover:border-bamboo hover:bg-bamboo/5 text-ink text-xs sm:text-sm text-left transition-colors cursor-pointer flex items-start gap-2.5"
          >
            <span class="inline-flex items-center justify-center w-5 h-5 rounded-md bg-bamboo/15 text-bamboo text-[11px] font-semibold flex-shrink-0 mt-0.5">{{ opt.key }}</span>
            <span class="leading-relaxed">{{ opt.text }}</span>
          </button>
        </div>

        <!-- Slider -->
        <div v-else-if="currentQuestion.type === 'slider'" class="w-full space-y-4 mt-1">
          <div class="flex justify-between text-xs text-ink-soft gap-3">
            <span class="max-w-[44%] text-left">{{ currentQuestion.sliderConfig?.leftLabel }}</span>
            <span class="max-w-[44%] text-right">{{ currentQuestion.sliderConfig?.rightLabel }}</span>
          </div>
          <input
            type="range"
            v-model.number="sliderValue"
            :min="currentQuestion.sliderConfig?.min ?? 0"
            :max="currentQuestion.sliderConfig?.max ?? 100"
            class="w-full accent-[#b8433e] cursor-pointer"
          />
          <div class="text-center text-2xl font-ink font-semibold text-rouge">{{ sliderValue }}</div>
          <button
            type="button"
            @click="selectOption(String(sliderValue))"
            class="w-full py-3 rounded-xl bg-rouge text-white text-sm font-ink tracking-widest hover:bg-rouge/90 transition-colors cursor-pointer"
          >
            确认刻度
          </button>
        </div>

        <!-- Ranking (Click-to-rank) -->
        <div v-else-if="currentQuestion.type === 'ranking'" class="w-full space-y-2.5">
          <p class="text-xs text-ink-soft mb-2">
            按心中顺位依次点选（{{ rankingSelections.length }}/{{ currentQuestion.options?.length || 4 }}）
          </p>
          <button
            v-for="opt in currentQuestion.options"
            :key="opt.key"
            type="button"
            @click="toggleRanking(opt.key)"
            :disabled="rankingSelections.includes(opt.key) && rankingSelections[rankingSelections.length - 1] !== opt.key"
            class="w-full py-3 px-4 rounded-xl border text-xs sm:text-sm text-left transition-colors cursor-pointer flex items-center gap-2.5"
            :class="rankingSelections.includes(opt.key)
              ? 'bg-rouge/10 border-rouge text-ink font-medium'
              : 'bg-paper border-ink/15 text-ink-muted hover:border-ink/30'"
          >
            <span
              v-if="rankingSelections.includes(opt.key)"
              class="inline-flex items-center justify-center w-5 h-5 rounded-md bg-rouge text-white text-[11px] font-semibold flex-shrink-0"
            >{{ rankingSelections.indexOf(opt.key) + 1 }}</span>
            <span v-else class="inline-flex items-center justify-center w-5 h-5 rounded-md bg-paper-muted text-ink-soft text-[11px] flex-shrink-0">·</span>
            <span class="leading-relaxed">{{ opt.text }}</span>
          </button>
          <button
            v-if="rankingSelections.length === (currentQuestion.options?.length || 4)"
            type="button"
            @click="submitRanking"
            class="w-full mt-2 py-3 rounded-xl bg-rouge text-white text-sm font-ink tracking-widest hover:bg-rouge/90 transition-colors cursor-pointer"
          >
            确认排序
          </button>
        </div>
      </div>
    </Transition>

    <!-- 上一题按钮 (Normal Flow Below Card — Zero Collision) -->
    <div v-if="globalIndex > 0 && !showPhasePopup" class="flex justify-center pt-1">
      <button
        type="button"
        @click="prevQuestion"
        class="px-4 py-2 rounded-lg text-xs text-ink-soft hover:text-ink hover:bg-paper-muted transition-colors cursor-pointer"
      >
        ← 返回上一题
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { phases, type Question } from '../../data/peachBlossomQuestions'
import api from '../../services/api'

const emit = defineEmits<{
  (e: 'complete', answers: Record<number, string>): void
}>()

const phaseIndex = ref(0)
const questionIndexInPhase = ref(0)
const answers = ref<Record<number, string>>({})
const showPhasePopup = ref(false)
const sliderValue = ref(50)
const rankingSelections = ref<string[]>([])
const isSavingStage = ref(false)
const lastCoinsGranted = ref(0)
const isRestoringProgress = ref(false)

const currentPhase = computed(() => phases[phaseIndex.value])
const currentQuestion = computed<Question | undefined>(() => {
  const phase = currentPhase.value
  if (!phase) return undefined
  return phase.questions[questionIndexInPhase.value]
})

const totalQuestions = computed(() => phases.reduce((sum, p) => sum + p.questions.length, 0))
const globalIndex = computed(() => {
  let idx = 0
  for (let i = 0; i < phaseIndex.value; i++) {
    idx += phases[i].questions.length
  }
  return idx + questionIndexInPhase.value
})

// Reset slider and ranking when question changes
watch(currentQuestion, () => {
  if (!isRestoringProgress.value) {
    sliderValue.value = 50
    rankingSelections.value = []
  }
})

function selectOption(value: string) {
  if (!currentQuestion.value) return
  answers.value[currentQuestion.value.id] = value
  nextQuestion()
}

function toggleRanking(key: string) {
  const idx = rankingSelections.value.indexOf(key)
  if (idx !== -1) {
    // Only allow removing the last selected item
    if (idx === rankingSelections.value.length - 1) {
      rankingSelections.value.pop()
    }
  } else {
    rankingSelections.value.push(key)
  }
}

function submitRanking() {
  if (!currentQuestion.value) return
  answers.value[currentQuestion.value.id] = rankingSelections.value.join(',')
  nextQuestion()
}

function nextQuestion() {
  const phase = currentPhase.value
  if (!phase) return

  if (questionIndexInPhase.value < phase.questions.length - 1) {
    questionIndexInPhase.value++
  } else {
    // End of phase — save stage data
    saveCurrentStage()
    if (phaseIndex.value < phases.length - 1) {
      showPhasePopup.value = true
    } else {
      // All done — wait for save then emit
      showPhasePopup.value = true
    }
  }
}

function prevQuestion() {
  if (questionIndexInPhase.value > 0) {
    questionIndexInPhase.value--
  } else if (phaseIndex.value > 0) {
    // 回到上一阶段的最后一题
    phaseIndex.value--
    questionIndexInPhase.value = phases[phaseIndex.value].questions.length - 1
  }
  // 清除当前题目的已有答案，让用户重新选择
  if (currentQuestion.value) {
    delete answers.value[currentQuestion.value.id]
  }
}

async function saveCurrentStage() {
  const phase = currentPhase.value
  if (!phase) return

  isSavingStage.value = true
  lastCoinsGranted.value = 0

  // 收集本阶段所有答案
  const stageAnswers: Record<string, string> = {}
  for (const q of phase.questions) {
    if (answers.value[q.id] !== undefined) {
      stageAnswers[`q${q.id}_${q.tag}`] = answers.value[q.id]
    }
  }

  try {
    const res = await api.metaphysics.savePeachBlossomStage(phase.id, stageAnswers)
    if (res.ok && res.data) {
      const data = res.data as any
      lastCoinsGranted.value = data.coins_granted || 0
    }
  } catch (err) {
    console.error('[PeachBlossom] 保存阶段失败:', err)
  } finally {
    isSavingStage.value = false
  }
}

function advancePhase() {
  showPhasePopup.value = false
  lastCoinsGranted.value = 0
  if (phaseIndex.value >= phases.length - 1) {
    // 最后一个阶段完成
    emit('complete', answers.value)
  } else {
    phaseIndex.value++
    questionIndexInPhase.value = 0
  }
}

// 恢复已保存的进度
onMounted(async () => {
  try {
    const res = await api.metaphysics.getPeachBlossomProgress()
    if (!res.ok || !res.data) return

    const data = res.data as any
    const savedStage = data.current_stage || 0
    const savedStageData = data.stage_data || {}

    if (savedStage <= 0) return

    isRestoringProgress.value = true

    // 恢复答案
    for (let s = 1; s <= savedStage; s++) {
      const sData = savedStageData[`stage_${s}`] || {}
      for (const [key, value] of Object.entries(sData)) {
        // key 格式: q1_tag or q12_tag
        const match = key.match(/^q(\d+)_/)
        if (match) {
          answers.value[parseInt(match[1])] = value as string
        }
      }
    }

    // 跳转到下一阶段（已完成的阶段之后）
    if (savedStage < phases.length) {
      phaseIndex.value = savedStage
      questionIndexInPhase.value = 0
    } else {
      // 全部完成了（理论上不会到这里，因为 PeachBlossomView 会直接显示报告）
      phaseIndex.value = phases.length - 1
      questionIndexInPhase.value = phases[phases.length - 1].questions.length - 1
    }

    isRestoringProgress.value = false
  } catch (err) {
    console.error('[PeachBlossom] 恢复进度失败:', err)
    isRestoringProgress.value = false
  }
})
</script>

<style scoped>
.card-slide-enter-active,
.card-slide-leave-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}
.card-slide-enter-from {
  opacity: 0;
  transform: translateY(40px) scale(0.95);
}
.card-slide-leave-to {
  opacity: 0;
  transform: translateY(-40px) scale(1.05);
}

.popup-fade-enter-active,
.popup-fade-leave-active {
  transition: all 0.5s ease;
}
.popup-fade-enter-from,
.popup-fade-leave-to {
  opacity: 0;
}
.popup-fade-enter-from .bg-white\/90,
.popup-fade-leave-to .bg-white\/90 {
  transform: scale(0.8);
}

.question-card {
  border-top-left-radius: 40%;
  border-bottom-right-radius: 40%;
  border-top-right-radius: 10%;
  border-bottom-left-radius: 10%;
}

.slider-input {
  -webkit-appearance: none;
  appearance: none;
  height: 6px;
  border-radius: 3px;
  background: linear-gradient(to right, #93c5fd, #f9a8d4);
  outline: none;
}
.slider-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: linear-gradient(135deg, #f472b6, #ec4899);
  border: 3px solid white;
  box-shadow: 0 2px 8px rgba(244, 114, 182, 0.5);
  cursor: pointer;
}
</style>
