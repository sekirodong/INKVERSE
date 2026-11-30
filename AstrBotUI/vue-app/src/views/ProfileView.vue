<template>
  <div class="min-h-screen song-canvas pt-20 sm:pt-24 pb-24 sm:pb-12">
    <div class="max-w-[1120px] mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Loading -->
      <div v-if="isLoading" class="flex flex-col items-center justify-center py-24 gap-3 text-ink-soft">
        <Loader2 :size="28" class="animate-spin text-bamboo" />
        <p class="text-xs font-ink tracking-widest">正在启封藏经阁…</p>
      </div>

      <!-- Error -->
      <div v-else-if="error" class="song-card max-w-md mx-auto my-16 px-6 py-10 text-center space-y-4">
        <p class="text-sm text-rouge">{{ error }}</p>
        <button
          type="button"
          @click="loadData"
          class="px-6 py-2 bg-rouge text-white text-xs font-ink tracking-widest rounded-xl hover:bg-rouge/90 transition-colors cursor-pointer"
        >
          重新加载
        </button>
      </div>

      <!-- Main Editorial Content (方向 A: 宋韵宣纸 · 留白画卷) -->
      <main v-else class="space-y-6 lg:space-y-8">
        <!-- Masthead -->
        <section class="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-5 border-b border-ink/10">
          <div class="space-y-1.5">
            <div class="inline-flex items-center gap-2 text-xs text-ink-soft">
              <span class="song-seal text-[11px] px-1.5 py-0.5">藏经阁</span>
              <span>墨友编号 {{ authStore.uid || '-' }}</span>
              <span
                v-if="authStore.isVerified"
                class="text-[11px] text-bamboo bg-bamboo/10 border border-bamboo/25 px-2 py-0.5 rounded"
              >
                已验证
              </span>
            </div>
            <h1 class="text-2xl sm:text-3xl font-ink font-semibold text-ink tracking-wider">
              {{ authStore.username || '墨友' }}的灵魂书斋
            </h1>
          </div>

          <button
            type="button"
            @click="loadData"
            class="self-start sm:self-end inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-ink/15 bg-paper-card text-xs text-ink-muted hover:text-ink hover:border-ink/30 transition-colors cursor-pointer"
          >
            <RefreshCw :size="14" />
            <span>同步档案</span>
          </button>
        </section>

        <!-- Asymmetric 7:5 Layout -->
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
          <!-- Left 7 Columns: Badges, Soul Scrolls, Earth Archive & Hobbies -->
          <div class="lg:col-span-7 space-y-6">
            <!-- 灵魂徽章 (三枚宋韵印笺) -->
            <section class="song-card px-5 sm:px-6 py-5 space-y-4">
              <div class="flex items-baseline justify-between pb-3 border-b border-ink/10">
                <h2 class="text-base font-ink font-semibold text-ink tracking-wider">灵魂印记</h2>
                <span class="text-xs text-ink-soft">点选进入对应命盘</span>
              </div>

              <div class="grid grid-cols-3 gap-3">
                <!-- MBTI -->
                <button
                  type="button"
                  @click="router.push('/mbti')"
                  class="group rounded-xl bg-paper border border-ink/10 hover:border-bamboo px-3 py-4 flex flex-col items-center justify-center gap-1.5 transition-colors cursor-pointer"
                >
                  <span class="text-[11px] font-ink text-bamboo">灵魂 MBTI</span>
                  <span class="text-lg sm:text-xl font-ink font-bold text-ink tracking-wider">
                    {{ mbtiResult ? mbtiResult.personality_type : '未测' }}
                  </span>
                  <span class="text-[11px] text-ink-soft group-hover:text-bamboo transition-colors">
                    {{ mbtiResult ? '查看档案' : '前往探索' }}
                  </span>
                </button>

                <!-- 五行八字 -->
                <button
                  type="button"
                  @click="router.push('/bazi')"
                  class="group rounded-xl bg-paper border border-ink/10 hover:border-rouge px-3 py-4 flex flex-col items-center justify-center gap-1.5 transition-colors cursor-pointer"
                >
                  <span class="text-[11px] font-ink text-rouge">四柱五行</span>
                  <span class="text-lg sm:text-xl font-ink font-bold text-ink tracking-wider">
                    {{ baziWuXing || '未排' }}
                  </span>
                  <span class="text-[11px] text-ink-soft group-hover:text-rouge transition-colors">
                    {{ baziWuXing ? '查看命盘' : '前往排盘' }}
                  </span>
                </button>

                <!-- 主命九数 -->
                <button
                  type="button"
                  @click="router.push('/nine-numbers')"
                  class="group rounded-xl bg-paper border border-ink/10 hover:border-gamboge px-3 py-4 flex flex-col items-center justify-center gap-1.5 transition-colors cursor-pointer"
                >
                  <span class="text-[11px] font-ink text-gamboge">主命九数</span>
                  <span class="text-lg sm:text-xl font-ink font-bold text-ink tracking-wider">
                    {{ ninenumbersLifePath || '未启' }}
                  </span>
                  <span class="text-[11px] text-ink-soft group-hover:text-gamboge transition-colors">
                    {{ ninenumbersLifePath ? '查看九宫' : '前往解封' }}
                  </span>
                </button>
              </div>
            </section>

            <!-- 灵魂卷轴 (AI 归档报告) -->
            <section class="song-card px-5 sm:px-6 py-5 space-y-4">
              <div class="flex items-baseline justify-between pb-3 border-b border-ink/10">
                <h2 class="text-base font-ink font-semibold text-ink tracking-wider">灵魂卷轴</h2>
                <span class="text-xs text-ink-soft">已归档 {{ soulReports.length }} 卷</span>
              </div>

              <div v-if="soulReports.length === 0" class="py-8 text-center text-xs text-ink-soft leading-relaxed">
                完成 MBTI、八字排盘、灵宫九数或桃花谭解读后，AI 卷轴将自动收录于此。
              </div>

              <div v-else class="space-y-3">
                <div
                  v-for="report in soulReports"
                  :key="report.report_type"
                  class="rounded-xl bg-paper border border-ink/10 overflow-hidden transition-colors hover:border-ink/20"
                >
                  <button
                    type="button"
                    @click="toggleReport(report.report_type)"
                    class="w-full px-4 py-3.5 flex items-center justify-between gap-3 text-left cursor-pointer"
                  >
                    <div class="flex items-center gap-2.5 min-w-0">
                      <span class="song-seal text-[10px] px-1.5 py-0.5 flex-shrink-0">卷</span>
                      <span class="text-sm font-ink font-semibold text-ink truncate">
                        {{ reportLabel(report.report_type) }}
                      </span>
                      <span
                        v-if="report.badge_label"
                        class="text-[11px] text-bamboo bg-bamboo/10 border border-bamboo/20 px-2 py-0.5 rounded flex-shrink-0"
                      >
                        {{ report.badge_label }}
                      </span>
                    </div>
                    <div class="flex items-center gap-2.5 flex-shrink-0">
                      <span class="text-[11px] text-ink-soft hidden xs:inline">
                        {{ report.updated_at ? new Date(report.updated_at).toLocaleDateString('zh-CN') : '' }}
                      </span>
                      <span
                        class="text-[10px] text-ink-soft transition-transform duration-200"
                        :class="{ 'rotate-180': expandedReport === report.report_type }"
                      >
                        ▼
                      </span>
                    </div>
                  </button>

                  <transition name="accordion">
                    <div
                      v-if="expandedReport === report.report_type"
                      class="px-4 pb-4 pt-2 border-t border-ink/10 bg-paper-card/80 space-y-2.5"
                    >
                      <template v-if="parseSoulDimensions(report.ai_summary).length > 0">
                        <div
                          v-for="(dim, idx) in parseSoulDimensions(report.ai_summary)"
                          :key="idx"
                          class="rounded-lg bg-paper border border-ink/10 p-3 space-y-1"
                        >
                          <div class="text-xs font-ink font-semibold text-ink">{{ dim.title }}</div>
                          <p class="text-xs text-ink-muted leading-relaxed">{{ dim.text }}</p>
                        </div>
                      </template>
                      <p v-else class="text-xs text-ink-muted leading-relaxed whitespace-pre-line">
                        {{ report.ai_summary }}
                      </p>
                    </div>
                  </transition>
                </div>
              </div>
            </section>

            <!-- 地球档案与兴趣森林 -->
            <section class="song-card px-5 sm:px-6 py-5 space-y-5">
              <!-- 地球档案 -->
              <div class="space-y-3">
                <div class="flex items-center justify-between pb-2.5 border-b border-ink/10">
                  <h2 class="text-base font-ink font-semibold text-ink tracking-wider">地球档案</h2>
                  <button
                    v-if="!isEditingArchive"
                    type="button"
                    @click="isEditingArchive = true"
                    class="inline-flex items-center gap-1 text-xs text-bamboo hover:text-ink transition-colors cursor-pointer"
                  >
                    <Pencil :size="12" />
                    <span>{{ hasArchiveData ? '编辑' : '补充档案' }}</span>
                  </button>
                </div>

                <div v-if="isEditingArchive" class="space-y-2.5">
                  <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    <input v-model="earthArchive.location" placeholder="所在城市" class="archive-input" />
                    <input v-model="earthArchive.height" placeholder="身高 cm" class="archive-input" />
                    <input v-model="earthArchive.education" placeholder="学校 / 专业" class="archive-input" />
                    <input v-model="earthArchive.job" placeholder="职业" class="archive-input" />
                  </div>
                  <div class="flex items-center gap-2 pt-1">
                    <button
                      type="button"
                      @click="saveArchive"
                      class="px-4 py-1.5 rounded-lg bg-bamboo text-white text-xs font-ink tracking-wider hover:bg-bamboo/90 transition-colors cursor-pointer"
                    >
                      保存档案
                    </button>
                    <button
                      type="button"
                      @click="isEditingArchive = false"
                      class="px-4 py-1.5 rounded-lg border border-ink/15 text-xs text-ink-muted hover:text-ink transition-colors cursor-pointer"
                    >
                      取消
                    </button>
                  </div>
                </div>

                <div v-else class="flex flex-wrap gap-2">
                  <div v-if="earthArchive.location" class="archive-chip">
                    <MapPin :size="13" class="text-rouge" />
                    <span>{{ earthArchive.location }}</span>
                  </div>
                  <div v-if="earthArchive.height" class="archive-chip">
                    <Ruler :size="13" class="text-bamboo" />
                    <span>{{ earthArchive.height }} cm</span>
                  </div>
                  <div v-if="earthArchive.education" class="archive-chip">
                    <GraduationCap :size="13" class="text-indigo" />
                    <span>{{ earthArchive.education }}</span>
                  </div>
                  <div v-if="earthArchive.job" class="archive-chip">
                    <Briefcase :size="13" class="text-gamboge" />
                    <span>{{ earthArchive.job }}</span>
                  </div>
                  <p v-if="!hasArchiveData" class="text-xs text-ink-soft">
                    尚未填写地球档案，点击右上角即可补充。
                  </p>
                </div>
              </div>

              <!-- 兴趣森林 -->
              <div class="space-y-3 pt-2 border-t border-ink/10">
                <h2 class="text-base font-ink font-semibold text-ink tracking-wider">兴趣森林</h2>
                <div class="flex flex-wrap gap-2">
                  <span
                    v-for="tag in userInterests"
                    :key="tag"
                    class="px-3 py-1 rounded-lg bg-bamboo/10 border border-bamboo/20 text-xs text-bamboo"
                  >
                    {{ tag }}
                  </span>
                  <p v-if="userInterests.length === 0" class="text-xs text-ink-soft">
                    完成桃花谭档案后将自动展示你的兴趣标签。
                  </p>
                </div>
              </div>
            </section>
          </div>

          <!-- Right 5 Columns: Ink Coin Ledger & Transactions -->
          <aside class="lg:col-span-5 space-y-6">
            <!-- 墨币资产卡 -->
            <section class="rounded-2xl bg-gradient-to-br from-[#23292C] to-[#344741] text-[#F6F3EC] p-5 sm:p-6 border border-gamboge/30 shadow-md space-y-5">
              <div class="flex items-start justify-between gap-3">
                <div class="space-y-1">
                  <div class="inline-flex items-center gap-1.5 text-xs text-[#D5CEC2]">
                    <Coins :size="15" class="text-[#D4AF6A]" />
                    <span class="font-ink tracking-wider">墨币余额</span>
                  </div>
                  <p class="text-3xl sm:text-4xl font-ink font-semibold tracking-tight text-white">
                    {{ account?.balance || 0 }}
                  </p>
                </div>

                <button
                  type="button"
                  @click="router.push('/recharge')"
                  class="px-4 py-2 rounded-xl bg-gamboge text-white text-xs font-ink tracking-widest hover:bg-gamboge/90 transition-colors cursor-pointer"
                >
                  充值墨币
                </button>
              </div>

              <div class="grid grid-cols-2 gap-3 pt-4 border-t border-white/15">
                <div class="space-y-0.5">
                  <div class="flex items-center gap-1 text-[11px] text-[#C8C0B4]">
                    <TrendingUp :size="13" class="text-[#8EB5A5]" />
                    <span>累计获得</span>
                  </div>
                  <p class="text-base font-ink font-semibold text-white">
                    {{ account?.total_earned || 0 }}
                  </p>
                </div>
                <div class="space-y-0.5">
                  <div class="flex items-center gap-1 text-[11px] text-[#C8C0B4]">
                    <TrendingDown :size="13" class="text-[#E09F9C]" />
                    <span>累计消费</span>
                  </div>
                  <p class="text-base font-ink font-semibold text-white">
                    {{ account?.total_spent || 0 }}
                  </p>
                </div>
              </div>
            </section>

            <!-- 交易记录 -->
            <section class="song-card px-5 py-5 space-y-4">
              <div class="flex items-center justify-between pb-3 border-b border-ink/10">
                <h3 class="text-base font-ink font-semibold text-ink tracking-wider flex items-center gap-2">
                  <Calendar :size="15" class="text-ink-soft" />
                  <span>墨币账册</span>
                </h3>
                <span class="text-xs text-ink-soft">最近记录</span>
              </div>

              <div v-if="transactions.length === 0" class="py-8 text-center text-xs text-ink-soft">
                暂无收支记录
              </div>

              <ul v-else class="divide-y divide-ink/10">
                <li
                  v-for="tx in transactions"
                  :key="tx.id"
                  class="py-3 first:pt-0 last:pb-0 flex items-center justify-between gap-3"
                >
                  <div class="min-w-0">
                    <p class="text-sm text-ink truncate">{{ tx.reason }}</p>
                    <p class="text-[11px] text-ink-soft mt-0.5">{{ formatDate(tx.created_at) }}</p>
                  </div>
                  <span
                    class="text-sm font-ink font-semibold flex-shrink-0"
                    :class="tx.type === 'earn' ? 'text-bamboo' : 'text-rouge'"
                  >
                    {{ tx.type === 'earn' ? '+' : '' }}{{ tx.amount }}
                  </span>
                </li>
              </ul>

              <div v-if="hasMore && transactions.length > 0" class="pt-2">
                <button
                  type="button"
                  @click="loadMoreTransactions"
                  :disabled="isLoadingMore"
                  class="w-full py-2 rounded-xl border border-ink/15 text-xs text-ink-muted hover:text-ink hover:bg-paper-muted transition-colors cursor-pointer disabled:opacity-50"
                >
                  {{ isLoadingMore ? '加载中…' : '加载更多记录' }}
                </button>
              </div>
            </section>
          </aside>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  Coins, TrendingUp, TrendingDown,
  Calendar, RefreshCw, Loader2, MapPin, Ruler,
  GraduationCap, Briefcase, Plus, Pencil,
  Droplets, Sparkles
} from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

interface InkCoinAccount {
  user_id: number
  balance: number
  total_earned: number
  total_spent: number
  updated_at: string
}

interface InkCoinTransaction {
  id: number
  amount: number
  type: 'earn' | 'spend'
  reason: string
  created_at: string
}

const router = useRouter()
const authStore = useAuthStore()

const account = ref<InkCoinAccount | null>(null)
const transactions = ref<InkCoinTransaction[]>([])
const mbtiResult = ref<any | null>(null)
const isLoading = ref(false)
const isLoadingMore = ref(false)
const error = ref<string | null>(null)
const currentPage = ref(1)
const hasMore = ref(false)

// 地球档案
const isEditingArchive = ref(false)
const earthArchive = ref({
  location: '',
  height: '',
  education: '',
  job: ''
})

const hasArchiveData = computed(() => {
  const a = earthArchive.value
  return !!(a.location || a.height || a.education || a.job)
})

function saveArchive() {
  isEditingArchive.value = false
  // TODO: 保存到后端
  localStorage.setItem('cangjing_archive', JSON.stringify(earthArchive.value))
}

// 兴趣标签 (来自桃花潭)
const userInterests = ref<string[]>([])
const baziWuXing = ref<string | null>(null)
const ninenumbersLifePath = ref<string | null>(null)

// 灵魂卷轴
interface SoulReportItem {
  report_type: string
  badge_label: string
  ai_summary: string
  report_data: any
  created_at: string
  updated_at: string
}
const soulReports = ref<SoulReportItem[]>([])
const expandedReport = ref<string | null>(null)

function toggleReport(type: string) {
  expandedReport.value = expandedReport.value === type ? null : type
}

function reportEmoji(type: string): string {
  const map: Record<string, string> = {
    mbti: '🧠', bazi: '☘️', nine_numbers: '🔢', peach_blossom: '🌸'
  }
  return map[type] || '📄'
}

function reportLabel(type: string): string {
  const map: Record<string, string> = {
    mbti: 'MBTI 灵魂底色', bazi: '八字命理', nine_numbers: '灵宫九数', peach_blossom: '桃花潭画像'
  }
  return map[type] || type
}

/** 解析 AI 报告中的维度标记，返回结构化段落 */
function parseSoulDimensions(text: string): { emoji: string; title: string; text: string }[] {
  if (!text || !text.includes('【维度')) return []

  // 通用维度标题正则：匹配 【维度X：标题】 或 【维度X:标题】
  const regex = /【维度[一二三四五六七八九十\d]+[：:]([^】]+)】/g
  const matches = [...text.matchAll(regex)]
  if (matches.length === 0) return []

  const defaultEmojis = ['🧠', '💼', '💑', '🔋', '💌', '📈', '🌿', '✨']
  const results: { emoji: string; title: string; text: string }[] = []

  for (let i = 0; i < matches.length; i++) {
    const match = matches[i]
    const fullTag = match[0]
    const title = match[1].trim()
    const startIdx = (match.index ?? 0) + fullTag.length
    const endIdx = i + 1 < matches.length ? (matches[i + 1].index ?? text.length) : text.length
    const content = text.slice(startIdx, endIdx).trim()
    if (!content) continue
    results.push({
      emoji: defaultEmojis[i] || '✨',
      title,
      text: content,
    })
  }

  return results
}

function getBaziBadgeClass() {
  if (!baziWuXing.value) return 'badge-blue'
  const map: Record<string, string> = {
    '金': 'badge-gold',
    '木': 'badge-green',
    '水': 'badge-blue',
    '火': 'badge-red',
    '土': 'badge-orange'
  }
  return map[baziWuXing.value] || 'badge-blue'
}

const loadData = async () => {
  isLoading.value = true
  error.value = null

  try {
    const accountRes = await api.metaphysics.getInkCoins()
    if (accountRes.ok && accountRes.data) {
      account.value = accountRes.data as InkCoinAccount
    } else {
      account.value = {
        user_id: 0, balance: 0, total_earned: 0, total_spent: 0,
        updated_at: new Date().toISOString()
      }
    }

    const txRes = await api.metaphysics.getInkCoinTransactions(1, 20)
    if (txRes.ok && txRes.data) {
      transactions.value = (txRes.data as any).transactions || []
      hasMore.value = (txRes.data as any).pagination?.has_more || false
      currentPage.value = 1
    } else {
      transactions.value = []
    }

    try {
      const mbtiRes = await api.metaphysics.getMBTIResult()
      if (mbtiRes.ok && mbtiRes.data) {
        mbtiResult.value = mbtiRes.data
      }
    } catch {
      console.log('[ProfileView] 用户尚未进行 MBTI 测试')
    }
  } catch (err: any) {
    console.error('[ProfileView] API error:', err)
    account.value = {
      user_id: 0, balance: 0, total_earned: 0, total_spent: 0,
      updated_at: new Date().toISOString()
    }
    transactions.value = []
  } finally {
    isLoading.value = false
  }
}

const loadMoreTransactions = async () => {
  if (isLoadingMore.value || !hasMore.value) return
  isLoadingMore.value = true
  try {
    const nextPage = currentPage.value + 1
    const txRes = await api.metaphysics.getInkCoinTransactions(nextPage, 20)
    if (txRes.ok && txRes.data) {
      transactions.value.push(...(txRes.data.transactions || []))
      hasMore.value = txRes.data.pagination?.has_more || false
      currentPage.value = nextPage
    }
  } catch (err) {
    console.error('Failed to load more:', err)
  } finally {
    isLoadingMore.value = false
  }
}

const formatDate = (dateStr: string) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  })
}

onMounted(async () => {
  // Load soul reports from API (replaces localStorage badge reads)
  try {
    const srRes = await api.metaphysics.getSoulReports()
    if (srRes.ok && srRes.data) {
      const reports = (srRes.data as any).reports || []
      soulReports.value = reports

      // Extract badge data from reports
      for (const r of reports) {
        if (r.report_type === 'bazi') baziWuXing.value = r.badge_label || null
        if (r.report_type === 'nine_numbers') ninenumbersLifePath.value = r.badge_label || null
      }
    }
  } catch (err) {
    console.log('[ProfileView] Soul reports API failed, falling back to localStorage', err)
    baziWuXing.value = localStorage.getItem('soul_badge_bazi')
    ninenumbersLifePath.value = localStorage.getItem('soul_badge_ninenumbers')
  }

  loadData()

  // 加载本地存储的档案（离线兜底）
  const saved = localStorage.getItem('cangjing_archive')
  if (saved) {
    try { earthArchive.value = JSON.parse(saved) } catch {}
  }

  // 从后端加载桃花潭数据（兴趣标签 + 地球档案）
  try {
    const res = await api.metaphysics.getPeachBlossomProfile()
    if (res.ok && res.data && res.data.is_complete) {
      userInterests.value = (res.data as any).tags || []
      // 用后端数据覆盖本地档案
      const d = res.data as any
      if (d.location || d.height || d.education || d.job) {
        earthArchive.value = {
          location: d.location || '',
          height: d.height || '',
          education: d.education || '',
          job: d.job || ''
        }
      }
    }
  } catch (err) {
    console.log('[ProfileView] 桃花潭数据加载失败，使用本地缓存')
    const savedTags = localStorage.getItem('peach_blossom_tags')
    if (savedTags) {
      try { userInterests.value = JSON.parse(savedTags) } catch {}
    }
  }
})
</script>

<style scoped>
.archive-input {
  width: 100%;
  padding: 0.55rem 0.8rem;
  border-radius: 10px;
  background: var(--bg-canvas, #f6f3ec);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  font-size: 0.8125rem;
  color: var(--text-primary, #1f2326);
  outline: none;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}

.archive-input:focus {
  background: var(--bg-surface, #fcfbf8);
  border-color: var(--brand-celadon, #4f7267);
}

.archive-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.375rem 0.75rem;
  border-radius: 8px;
  background: var(--bg-canvas, #f6f3ec);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  font-size: 0.75rem;
  color: var(--text-secondary, #4a5056);
}

.accordion-enter-active,
.accordion-leave-active {
  transition: opacity 0.2s ease;
}

.accordion-enter-from,
.accordion-leave-to {
  opacity: 0;
}
</style>
