<template>
  <div class="relative w-full min-h-screen overflow-x-hidden song-canvas pt-20 sm:pt-24 pb-24 sm:pb-10">
    <Transition name="screen-fade" mode="out-in">
      <!-- 加载状态 -->
      <div
        v-if="currentScreen === 'loading'"
        key="loading"
        class="relative z-10 flex flex-col items-center justify-center min-h-[65vh]"
      >
        <div class="w-8 h-8 border-2 border-ink/15 border-t-bamboo rounded-full animate-spin"></div>
        <p class="text-xs font-ink tracking-widest text-ink-soft mt-3">正在翻阅灵魂档案…</p>
      </div>

      <!-- 启卷说明（引导屏） -->
      <div
        v-else-if="currentScreen === 'intro'"
        key="intro"
        class="relative z-10 max-w-2xl mx-auto px-4 sm:px-6 pt-2"
      >
        <div class="song-card px-6 sm:px-9 py-8 space-y-6">
          <div class="flex items-center justify-between pb-4 border-b border-ink/10">
            <div class="space-y-1">
              <div class="inline-flex items-center gap-2">
                <span class="song-seal text-[11px] px-1.5 py-0.5">缘起</span>
                <span class="text-xs text-ink-soft">灵魂共振匹配</span>
              </div>
              <h1 class="text-2xl font-ink font-semibold text-ink tracking-widest">桃花谭 · 问心四卷</h1>
            </div>
            <button
              type="button"
              @click="$router.push('/peachblossom-match')"
              class="text-xs text-bamboo hover:text-ink transition-colors cursor-pointer whitespace-nowrap"
            >
              前往缘分广场 →
            </button>
          </div>

          <p class="text-sm text-ink-muted leading-relaxed">
            以四卷问心题卷勾勒你的灵魂轮廓，完成后将由 AI 生成专属灵魂画像，并每周为你推算契合的同频墨友。每完成一卷自动存档并可获墨币奖励。
          </p>

          <!-- 四卷结构总览 -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div
              v-for="(stage, idx) in stageOverview"
              :key="stage.title"
              class="rounded-xl bg-paper border border-ink/10 p-3.5 flex items-start gap-3"
            >
              <span class="song-seal text-[11px] px-1.5 py-1 flex-shrink-0">卷{{ idx + 1 }}</span>
              <div>
                <h3 class="text-sm font-ink font-semibold text-ink">{{ stage.title }}</h3>
                <p class="text-xs text-ink-soft mt-0.5 leading-relaxed">{{ stage.desc }}</p>
              </div>
            </div>
          </div>

          <div class="pt-2 flex flex-col sm:flex-row gap-3">
            <button
              type="button"
              @click="currentScreen = 'answering'"
              class="flex-1 py-3 px-6 rounded-xl bg-rouge text-white font-ink tracking-widest text-sm hover:bg-rouge/90 transition-colors cursor-pointer"
            >
              {{ hasSavedProgress ? '继续上次问心进度' : '启卷作答' }}
            </button>
            <button
              type="button"
              @click="currentScreen = 'profile-completion'"
              class="py-3 px-5 rounded-xl border border-ink/15 bg-paper text-ink-muted text-sm font-ink tracking-wider hover:border-bamboo hover:text-ink transition-colors cursor-pointer"
            >
              完善地球档案
            </button>
          </div>
        </div>
      </div>

      <!-- AI 解读报告 -->
      <div
        v-else-if="currentScreen === 'report'"
        key="report"
        class="relative z-10 flex flex-col items-center w-full px-4 sm:px-6 pt-2"
      >
        <div class="w-full max-w-2xl mx-auto">
          <div class="report-card">
            <div class="report-header">
              <span class="song-seal text-xs px-2 py-0.5 mb-2">灵魂画像</span>
              <h2 class="report-title">桃花谭 · 藏经阁解读</h2>
              <p class="report-subtitle">观照内在频率，寻觅同频知音</p>
            </div>

            <!-- 生成中状态 -->
            <div v-if="isGeneratingReport" class="report-generating">
              <div class="generating-spinner"></div>
              <p class="generating-text">正在推演你的灵魂画像…</p>
              <p class="generating-hint">约需 20–30 秒，请稍候片刻</p>
            </div>

            <!-- 报告内容 -->
            <div v-else-if="reportContent" class="report-content" v-html="renderedReport"></div>

            <!-- 生成失败 -->
            <div v-else class="report-error">
              <p>解读生成失败，请重试</p>
              <button type="button" @click="generateReport" class="retry-btn">重新生成</button>
            </div>

            <!-- 底部信息 -->
            <div v-if="!isGeneratingReport && reportContent" class="report-footer">
              <p class="footer-date">生成于 {{ reportDate }}</p>
              <p class="footer-hint">愿清风明月与同频之人相逢</p>
            </div>

            <!-- 操作入口 -->
            <div v-if="!isGeneratingReport" class="mt-6 flex flex-col sm:flex-row gap-3">
              <button
                type="button"
                @click="$router.push('/peachblossom-match')"
                class="flex-1 py-3 rounded-xl bg-rouge text-white font-ink tracking-widest text-sm hover:bg-rouge/90 transition-colors cursor-pointer"
              >
                进入桃花谭 · 寻觅缘分
              </button>
              <button
                type="button"
                @click="currentScreen = 'profile-completion'"
                class="py-3 px-5 rounded-xl border border-ink/15 bg-paper text-ink-muted text-sm font-ink tracking-wider hover:border-bamboo hover:text-ink transition-colors cursor-pointer"
              >
                编辑档案标签
              </button>
            </div>
          </div>

          <!-- 管理员测试入口 -->
          <button
            v-if="isAdmin"
            type="button"
            @click="currentScreen = 'answering'"
            class="mt-4 w-full py-2.5 rounded-xl bg-rouge/10 text-rouge text-xs font-medium border border-rouge/20 hover:bg-rouge/15 transition-colors cursor-pointer"
          >
            重新填写（管理员测试）
          </button>
        </div>
      </div>

      <!-- 答题中 -->
      <div v-else-if="currentScreen === 'answering'" key="answering" class="relative z-10 min-h-[75vh]">
        <AnsweringScreen @complete="onAnsweringComplete" />
      </div>

      <!-- 填写个人档案 -->
      <div v-else-if="currentScreen === 'profile-completion'" key="profile-completion" class="relative z-10 min-h-[75vh]">
        <ProfileCompletionScreen
          :answers="questionnaireAnswers"
          @complete="onProfileComplete"
        />
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import AnsweringScreen from '../components/peachblossom/AnsweringScreen.vue'
import ProfileCompletionScreen from '../components/peachblossom/ProfileCompletionScreen.vue'
import api from '../services/api'
import { useAuthStore } from '../stores/auth'

type Screen = 'loading' | 'intro' | 'answering' | 'profile-completion' | 'report'

const authStore = useAuthStore()
const isAdmin = computed(() => authStore.isAdmin)

const currentScreen = ref<Screen>('loading')
const hasSavedProgress = ref(false)
const questionnaireAnswers = ref<Record<number, string>>({})

const stageOverview = [
  { title: '当前重力', desc: '梳理当下的生活重心、精力状态与心境走向' },
  { title: '浮生日常', desc: '描绘日常节奏、偏好与独处时的真实模样' },
  { title: '精神旷野', desc: '探索价值观、审美意趣与内在精神世界' },
  { title: '情感回声', desc: '映照亲密关系里的边界、表达与期待' },
]

// 报告相关
const isGeneratingReport = ref(false)
const reportContent = ref('')
const reportDate = ref('')

function escapeHtml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function markdownToHtml(md: string): string {
  return escapeHtml(md)
    .replace(/【维度[一二三四五六七八九十\d]+[：:]([^】]+)】/g, '<h3 class="report-h3">$1</h3>')
    .replace(/### (.+)/g, '<h3 class="report-h3">$1</h3>')
    .replace(/## (.+)/g, '<h2 class="report-h2">$1</h2>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br/>')
}

const renderedReport = computed(() => markdownToHtml(reportContent.value))

async function generateReport() {
  isGeneratingReport.value = true
  reportContent.value = ''
  try {
    const res = await api.metaphysics.generatePeachBlossomReading()
    if (res.ok && (res as any).data?.reading) {
      reportContent.value = (res as any).data.reading
      reportDate.value = new Date().toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
      })
    }
  } catch (err) {
    console.error('[PeachBlossom] AI 解读失败:', err)
  } finally {
    isGeneratingReport.value = false
  }
}

onMounted(async () => {
  try {
    const res = await api.metaphysics.getPeachBlossomProfile()
    if (res.ok && res.data) {
      const profile = res.data as any
      if (profile.is_complete) {
        currentScreen.value = 'report'
        await generateReport()
        return
      }
      hasSavedProgress.value = Boolean(profile.completed_stages?.length || profile.answers_count)
    }
    currentScreen.value = 'intro'
  } catch {
    currentScreen.value = 'intro'
  }
})

function onAnsweringComplete(answers: Record<number, string>) {
  questionnaireAnswers.value = answers
  currentScreen.value = 'profile-completion'
}

function onProfileComplete() {
  currentScreen.value = 'report'
  generateReport()
}
</script>

<style scoped>
.screen-fade-enter-active,
.screen-fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}
.screen-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.screen-fade-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.report-card {
  border-radius: var(--radius-card, 16px);
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14));
  box-shadow: var(--shadow-scroll);
  padding: 1.75rem 1.5rem;
}

.report-header {
  text-align: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1.25rem;
  border-bottom: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
}

.report-title {
  font-family: var(--font-serif-ink);
  font-size: 1.35rem;
  font-weight: 600;
  color: var(--brand-seal, #b8433e);
  letter-spacing: 0.12em;
  margin: 0.25rem 0 0;
}

.report-subtitle {
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  margin-top: 0.4rem;
  letter-spacing: 0.08em;
}

.report-generating {
  text-align: center;
  padding: 2.5rem 1rem;
}

.generating-spinner {
  width: 2.25rem;
  height: 2.25rem;
  border: 2px solid rgba(184, 67, 62, 0.18);
  border-top-color: var(--brand-seal, #b8433e);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

.generating-text {
  font-family: var(--font-serif-ink);
  font-size: 0.95rem;
  color: var(--text-primary, #1f2326);
}

.generating-hint {
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  margin-top: 0.35rem;
}

.report-content {
  font-size: 0.9rem;
  line-height: 1.85;
  color: var(--text-secondary, #4a5056);
}

.report-content :deep(.report-h2),
.report-content :deep(.report-h3) {
  font-family: var(--font-serif-ink);
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary, #1f2326);
  margin: 1.25rem 0 0.5rem;
  padding-left: 0.65rem;
  border-left: 2.5px solid var(--brand-seal, #b8433e);
}

.report-error {
  text-align: center;
  padding: 2rem 1rem;
  color: var(--text-muted, #757c82);
  font-size: 0.875rem;
}

.retry-btn {
  margin-top: 0.85rem;
  padding: 0.5rem 1.4rem;
  border-radius: 10px;
  border: none;
  background: var(--brand-seal, #b8433e);
  color: #fcfbf8;
  font-size: 0.8125rem;
  cursor: pointer;
}

.report-footer {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>
