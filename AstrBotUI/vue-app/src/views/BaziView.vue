<template>
  <div class="bazi-container">
    <!-- 墨币确认对话框 -->
    <InkCoinConfirmDialog
      v-if="showInkCoinDialog && inkCoinPriceInfo"
      :is-open="showInkCoinDialog"
      :feature-key="'bazi_basic'"
      :feature-name="inkCoinPriceInfo.feature_name"
      :price="inkCoinPriceInfo.price"
      :original-price="inkCoinPriceInfo.original_price"
      :current-balance="inkCoinPriceInfo.current_balance"
      :description="'根据出生时间排出八字命盘，了解五行属性'"
      @confirm="handleInkCoinConfirm"
      @cancel="handleInkCoinCancel"
      @recharge="() => router.push('/recharge')"
    />

    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
      </svg>
    </button>

    <!-- 背景装饰 -->
    <div class="bg-decorations">
      <div class="bg-blob bg-blob-1"></div>
      <div class="bg-blob bg-blob-2"></div>
    </div>

    <main class="main-content">
      <!-- 输入界面 -->
      <div v-if="appState === 'input'" class="input-view">
        <!-- Re-entry Detection Modal -->
        <transition name="fade">
          <div v-if="showReentryModal" class="reentry-modal-overlay">
            <div class="reentry-modal">
              <span class="song-seal bazi-modal-seal">命盘已录</span>
              <h3 class="reentry-title">你已完成过八字排盘</h3>
              <p class="reentry-badge">五行气脉：<span>{{ existingBadgeLabel }}</span></p>
              <p class="reentry-hint">重新排盘将覆盖原有报告</p>
              <div class="reentry-actions">
                <button type="button" @click="router.push('/profile')" class="reentry-btn-primary">前往藏经阁查看报告</button>
                <button type="button" @click="showReentryModal = false" class="reentry-btn-secondary">重新排盘</button>
              </div>
            </div>
          </div>
        </transition>

        <div class="header-text">
          <span class="song-seal bazi-header-seal">四柱命书</span>
          <h1 class="title">
            四柱八字 · 干支命盘
          </h1>
          <p class="description">以生辰年月日时推演天干地支、五行生克与大运流年，洞见生命气脉。</p>
        </div>

        <div class="form-card">
          <!-- 昵称 -->
          <div class="form-group">
            <label class="form-label">我们该怎么称呼你？</label>
            <input 
              v-model="formData.nickname"
              type="text" 
              placeholder="输入你的昵称"
              class="form-input"
            />
          </div>

          <!-- 性别 -->
          <div class="form-group">
            <label class="form-label">性别能量</label>
            <div class="gender-buttons">
              <button
                @click="formData.gender = 'yin'"
                :class="['gender-btn', { active: formData.gender === 'yin' }]"
              >
                <div class="gender-icon">
                  <div class="gender-dot"></div>
                </div>
                <span>阴 (柔和)</span>
              </button>
              <button
                @click="formData.gender = 'yang'"
                :class="['gender-btn', { active: formData.gender === 'yang' }]"
              >
                <div class="gender-icon">
                  <div class="gender-dot"></div>
                </div>
                <span>阳 (刚健)</span>
              </button>
            </div>
          </div>

          <!-- 日期类型 -->
          <div class="form-group">
            <div class="label-row">
              <label class="form-label">出生日期</label>
              <div class="calendar-toggle">
                <button 
                  @click="formData.isLunar = false"
                  :class="['toggle-btn', { active: !formData.isLunar }]"
                >
                  公历
                </button>
                <button 
                  @click="formData.isLunar = true"
                  :class="['toggle-btn', { active: formData.isLunar }]"
                >
                  农历
                </button>
              </div>
            </div>
            <div class="input-with-icon">
              <svg class="input-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                <line x1="16" y1="2" x2="16" y2="6"></line>
                <line x1="8" y1="2" x2="8" y2="6"></line>
                <line x1="3" y1="10" x2="21" y2="10"></line>
              </svg>
              <input 
                v-model="formData.birthDate"
                type="date" 
                :max="maxDate"
                class="form-input with-icon"
              />
            </div>
          </div>

          <!-- 出生时间 -->
          <div class="form-group">
            <label class="form-label">
              <span>出生时间</span>
              <span class="label-hint">精确到分钟，解锁更精细的命运轨迹</span>
            </label>
            <div class="input-with-icon">
              <svg class="input-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10"></circle>
                <polyline points="12 6 12 12 16 14"></polyline>
              </svg>
              <input 
                v-model="formData.birthTime"
                type="time" 
                :disabled="formData.unknownTime"
                class="form-input with-icon"
                :class="{ disabled: formData.unknownTime }"
              />
            </div>
            <label class="checkbox-label">
              <div :class="['checkbox', { checked: formData.unknownTime }]">
                <svg v-if="formData.unknownTime" class="check-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <polyline points="20 6 9 17 4 12"></polyline>
                </svg>
              </div>
              <span>我不知道具体出生时间（可能影响部分准确性）</span>
              <input 
                v-model="formData.unknownTime"
                type="checkbox" 
                class="hidden-checkbox"
                @change="handleUnknownTimeChange"
              />
            </label>
          </div>

          <!-- 出生地 -->
          <div class="form-group">
            <label class="form-label">出生地 (用于校对真太阳时)</label>
            <div class="location-inputs" style="display: flex; gap: 0.5rem;">
              <div class="input-with-icon" style="flex: 1.2;">
                <svg class="input-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
                  <circle cx="12" cy="10" r="3"></circle>
                </svg>
                <select 
                  v-model="formData.province"
                  @change="handleProvinceChange"
                  class="form-select with-icon"
                >
                  <option value="" disabled>省份</option>
                  <option v-for="p in provinceOptions" :key="p.code" :value="p.province">{{ p.name }}</option>
                </select>
              </div>
              <select 
                v-if="cityOptions.length > 0"
                v-model="formData.city"
                @change="handleCityChange"
                class="form-select"
                style="flex: 1;"
                :disabled="!formData.province"
              >
                <option value="" disabled>城市</option>
                <option v-for="c in cityOptions" :key="c.code" :value="c.city">{{ c.name }}</option>
              </select>
              <select 
                v-if="countyOptions.length > 0"
                v-model="formData.county"
                class="form-select"
                style="flex: 1;"
                :disabled="cityOptions.length > 0 && !formData.city"
              >
                <option value="" disabled>区县</option>
                <option v-for="a in countyOptions" :key="a.code" :value="a.code">{{ a.name }}</option>
              </select>
            </div>
          </div>

          <!-- 错误提示 -->
          <div v-if="error" class="error-message">
            <svg class="error-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="8" x2="12" y2="12"></line>
              <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
            <span>{{ error }}</span>
          </div>

          <!-- 提交按钮 -->
          <button @click="handleStart" class="submit-btn">
            <svg class="btn-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
            </svg>
            <span>开始数字命理之旅</span>
          </button>
        </div>
      </div>

      <!-- 加载界面 -->
      <div v-else-if="appState === 'loading'" class="loading-view">
        <div class="loading-animation">
          <!-- Tai Chi / Astrolabe Animation -->
          <div class="astrolabe">
            <div class="orbit orbit-1"></div>
            <div class="orbit orbit-2"></div>
            <div class="core-ink">
              <div class="ink-blur"></div>
              <div class="ink-center">
                <div class="ink-light"></div>
              </div>
            </div>
            <!-- Orbiting Elements -->
            <div class="orbiting-dot dot-1"></div>
            <div class="orbiting-dot dot-2"></div>
            <div class="orbiting-dot dot-3"></div>
            <div class="orbiting-dot dot-4"></div>
          </div>
          
          <!-- Carousel Text -->
          <div class="loading-messages">
            <transition name="fade" mode="out-in">
              <p :key="loadingMessageIndex" class="loading-message">
                {{ loadingMessages[loadingMessageIndex] }}
              </p>
            </transition>
          </div>
        </div>
      </div>

      <!-- 报告界面 -->
      <div v-else-if="appState === 'report' && baziResult" class="report-view">
        <div class="report-header">
          <h1 class="report-main-title">{{ formData.nickname }} 的专属命理报告</h1>
          <p class="report-subtitle">遇见更透明的自我</p>
          <div class="report-meta">
            <span>{{ baziResult.solarDate }} ({{ baziResult.xingQi }})</span>
            <span>{{ baziResult.lunarDate }}</span>
            <span>{{ baziResult.xingZuo }} · {{ baziResult.shengXiao }}年</span>
          </div>
        </div>

        <!-- Module 1: 四柱命盘 -->
        <section class="report-section">
          <div class="section-header">
            <div class="section-icon">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10"></circle>
                <polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"></polygon>
              </svg>
            </div>
            <h2 class="section-title">四柱命盘</h2>
          </div>

          <!-- 四柱干支表格 -->
          <div class="bazi-table">
            <div class="bazi-row bazi-header-row">
              <div class="bazi-cell"></div>
              <div v-for="p in baziResult.pillars" :key="p.name" class="bazi-cell bazi-col-header">{{ p.name }}</div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">十神</div>
              <div v-for="p in baziResult.pillars" :key="'ss'+p.name" class="bazi-cell bazi-shishen">{{ p.shiShenGan }}</div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">天干</div>
              <div v-for="p in baziResult.pillars" :key="'tg'+p.name" :class="['bazi-cell', 'bazi-gan', getPillarColorClass(p.wuXing)]">
                <span class="gan-char">{{ p.tianGan }}</span>
                <span class="gan-wx">{{ p.wuXing }}</span>
              </div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">地支</div>
              <div v-for="p in baziResult.pillars" :key="'dz'+p.name" :class="['bazi-cell', 'bazi-zhi', getPillarColorClass(p.wuXing)]">
                <span class="zhi-char">{{ p.diZhi }}</span>
              </div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">藏干</div>
              <div v-for="p in baziResult.pillars" :key="'cg'+p.name" class="bazi-cell bazi-hide">{{ p.hideGan }}</div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">纳音</div>
              <div v-for="p in baziResult.pillars" :key="'ny'+p.name" class="bazi-cell bazi-nayin">{{ p.naYin }}</div>
            </div>
            <div class="bazi-row">
              <div class="bazi-cell bazi-row-label">地势</div>
              <div v-for="p in baziResult.pillars" :key="'ds'+p.name" class="bazi-cell bazi-dishi">{{ p.diShi }}</div>
            </div>
          </div>

          <!-- 日主信息 -->
          <div class="day-master-info">
            <span class="dm-label">日主：</span>
            <span :class="['dm-value', getPillarColorClass(baziResult.dayMasterWuXing)]">
              {{ baziResult.dayMaster }}（{{ baziResult.dayMasterYinYang }}{{ baziResult.dayMasterWuXing }}）
            </span>
          </div>

          <!-- 五行统计 -->
          <div class="wuxing-stats">
            <h3 class="stats-title">五行能量分布</h3>
            <div class="wx-bars">
              <div v-for="wx in wuXingBars" :key="wx.label" class="wx-bar-row">
                <span class="wx-label">{{ wx.label }}</span>
                <div class="wx-bar-track">
                  <div :class="['wx-bar-fill', wx.cls]" :style="{ width: wx.pct + '%' }"></div>
                </div>
                <span class="wx-count">{{ wx.count }}</span>
              </div>
            </div>
          </div>
        </section>

        <!-- Module 2: 命理信息 -->
        <section class="report-section">
          <div class="section-header">
            <div class="section-icon">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"></path>
              </svg>
            </div>
            <h2 class="section-title">命理信息</h2>
          </div>

          <div class="mingli-grid">
            <div class="mingli-card">
              <span class="mingli-label">胎元</span>
              <span class="mingli-value">{{ baziResult.taiYuan }}</span>
            </div>
            <div class="mingli-card">
              <span class="mingli-label">命宫</span>
              <span class="mingli-value">{{ baziResult.mingGong }}</span>
            </div>
            <div class="mingli-card">
              <span class="mingli-label">身宫</span>
              <span class="mingli-value">{{ baziResult.shenGong }}</span>
            </div>
          </div>

          <div v-if="baziResult.jieQi || baziResult.xiShen" class="direction-info">
            <div v-if="baziResult.xiShen" class="dir-item"><span class="dir-label">喜神：</span>{{ baziResult.xiShen }}</div>
            <div v-if="baziResult.caiShen" class="dir-item"><span class="dir-label">财神：</span>{{ baziResult.caiShen }}</div>
            <div v-if="baziResult.fuShen" class="dir-item"><span class="dir-label">福神：</span>{{ baziResult.fuShen }}</div>
            <div v-if="baziResult.jieQi" class="dir-item"><span class="dir-label">节气：</span>{{ baziResult.jieQi }}</div>
          </div>
        </section>

        <!-- Module 3: 大运排盘 -->
        <section v-if="baziResult.daYunList.length > 0" class="report-section">
          <div class="section-header">
            <div class="section-icon">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
              </svg>
            </div>
            <h2 class="section-title">大运排盘</h2>
          </div>

          <p class="dayun-qiyun">
            {{ baziResult.qiYunAge }}岁起运
            <span v-if="baziResult.qiYunDate">（{{ baziResult.qiYunDate }}）</span>
          </p>

          <div class="dayun-timeline">
            <div v-for="(dy, idx) in baziResult.daYunList" :key="idx" class="dayun-card">
              <div class="dayun-age">{{ dy.startAge }}~{{ dy.endAge }}岁</div>
              <div class="dayun-ganzhi">{{ dy.ganZhi }}</div>
              <div class="dayun-year">{{ dy.startYear }}-{{ dy.endYear }}</div>
            </div>
          </div>
        </section>

        <!-- AI 五维度解读 -->
        <section class="report-section ai-section">
          <div class="section-header">
            <div class="section-icon ai-icon">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"></path>
                <path d="M12 6v6l4 2"></path>
              </svg>
            </div>
            <h2 class="section-title">AI 命理深度解读</h2>
          </div>

          <!-- AI 加载中 -->
          <div v-if="isAILoading" class="ai-loading-wrap">
            <div class="ai-loading-bar"></div>
            <p class="ai-loading-text">{{ aiLoadingMessages[aiLoadingMsgIdx % aiLoadingMessages.length] }}</p>
          </div>

          <!-- AI 出错 -->
          <div v-if="aiError" class="ai-error">
            <svg fill="none" stroke="currentColor" viewBox="0 0 24 24" class="ai-error-icon">
              <circle cx="12" cy="12" r="10"></circle>
              <line x1="12" y1="8" x2="12" y2="12"></line>
              <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
            <span>{{ aiError }}</span>
          </div>

          <!-- 加载中骨架屏（AI 完成前显示） -->
          <div v-if="isAILoading" class="ai-dimensions">
            <div v-for="dim in 5" :key="'sk'+dim" class="ai-dim-card">
              <div class="ai-dim-header">
                <span class="ai-dim-emoji">{{ ['🧠','💼','📈','💑','🌿'][dim-1] }}</span>
                <h3 class="ai-dim-title">{{ ['核心性格与内在驱动','天赋优势与社会价值','能量流转与生命周期','人际羁绊与情感关系','五行旺衰与身心平衡'][dim-1] }}</h3>
              </div>
              <div class="ai-dim-body">
                <div class="ai-skeleton"><div class="sk-line"></div><div class="sk-line sk-short"></div><div class="sk-line"></div></div>
              </div>
            </div>
          </div>

          <!-- AI 完成后一次性展示全部维度 -->
          <div v-if="aiDone && !aiError" class="ai-dimensions ai-reveal">
            <div v-for="(dim, idx) in aiDimensionCards" :key="idx" class="ai-dim-card active" :style="{ animationDelay: (idx * 0.12) + 's' }">
              <div class="ai-dim-header">
                <span class="ai-dim-emoji">{{ dim.emoji }}</span>
                <h3 class="ai-dim-title">{{ dim.title }}</h3>
              </div>
              <div class="ai-dim-body">
                <div class="ai-dim-text">{{ dim.text }}</div>
              </div>
            </div>
          </div>
        </section>

        <!-- Footer Disclaimer -->
        <div class="report-footer">
          <p class="disclaimer">
            <svg class="disclaimer-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
            </svg>
            提示📝：数字命理文化仅供参考和自我探索，生活的掌控始终掌握在你自己手中。
          </p>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { calculateBazi, type BaziResult } from '../services/baziService'
import { generateBaziInterpretation, buildAIRequest } from '../services/baziAIService'
import api from '../services/api'
import provinceData from '../assets/data/province.json'
import cityData from '../assets/data/city.json'
import areaData from '../assets/data/area.json'
import { useInkCoin } from '../composables/useInkCoin'
import InkCoinConfirmDialog from '../components/InkCoinConfirmDialog.vue'

const router = useRouter()

// 墨币系统
const { checkPrice, consumeCoins, balance } = useInkCoin()
const showInkCoinDialog = ref(false)
const inkCoinPriceInfo = ref<any>(null)

// 状态管理
const appState = ref<'input' | 'loading' | 'report'>('input')
const error = ref('')
const baziResult = ref<BaziResult | null>(null)

// Re-entry detection
const showReentryModal = ref(false)
const existingBadgeLabel = ref('')

// AI 解读状态
const isAILoading = ref(false)
const aiError = ref('')
const aiFullText = ref('')
const aiDone = ref(false)
const aiDimTexts = ref<string[]>(['', '', '', '', ''])
const aiLoadingMsgIdx = ref(0)
let aiLoadingTimer: ReturnType<typeof setInterval> | null = null

const aiLoadingMessages = [
  '正在解析你的日主能量...',
  '推演大运与流年交汇...',
  '洞察你的情感需求模型...',
  '绘制五行旺衰能量图谱...',
  '生成专属命理解读报告...'
]

/** 五维度卡片配置 (computed) */
const aiDimensionCards = computed(() => {
  return [
    { emoji: '🧠', title: '核心性格与内在驱动', text: aiDimTexts.value[0] },
    { emoji: '💼', title: '天赋优势与社会价值', text: aiDimTexts.value[1] },
    { emoji: '📈', title: '能量流转与生命周期', text: aiDimTexts.value[2] },
    { emoji: '💑', title: '人际羁绊与情感关系', text: aiDimTexts.value[3] },
    { emoji: '🌿', title: '五行旺衰与身心平衡', text: aiDimTexts.value[4] },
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

/** 启动 AI 解读 */
async function startAIInterpretation() {
  if (!baziResult.value) return
  isAILoading.value = true
  aiDone.value = false
  aiError.value = ''
  aiFullText.value = ''
  aiDimTexts.value = ['', '', '', '', '']

  // 加载消息轮播
  aiLoadingMsgIdx.value = 0
  aiLoadingTimer = setInterval(() => {
    aiLoadingMsgIdx.value++
  }, 3000)

  const aiReq = buildAIRequest(
    baziResult.value,
    formData.value.nickname || '你',
    formData.value.gender
  )

  await generateBaziInterpretation(
    aiReq,
    (chunk) => {
      // 后台静默累积文本，不实时展示
      aiFullText.value += chunk
    },
    () => {
      // 流结束 → 一次性解析并展示
      if (aiLoadingTimer) {
        clearInterval(aiLoadingTimer)
        aiLoadingTimer = null
      }
      aiDimTexts.value = parseAIDimensions(aiFullText.value)
      isAILoading.value = false
      aiDone.value = true

      // Save soul report to backend (fire-and-forget)
      if (baziResult.value) {
        const br = baziResult.value
        api.metaphysics.saveSoulReport('bazi', {
          report_data: {
            dayMaster: br.dayMaster,
            dayMasterWuXing: br.dayMasterWuXing,
            wuXingStats: br.wuXingStats,
            pillars: br.pillars?.map((p: any) => ({ name: p.name, tianGan: p.tianGan, diZhi: p.diZhi, wuXing: p.wuXing }))
          },
          ai_summary: aiFullText.value.slice(0, 5000),
          badge_label: br.dayMasterWuXing || '命'
        }).then(() => {
          console.log('[BaZi] Soul report saved successfully')
        }).catch((err: any) => {
          console.warn('[BaZi] Failed to save soul report:', err)
        })
      }
    },
    (err) => {
      if (aiLoadingTimer) {
        clearInterval(aiLoadingTimer)
        aiLoadingTimer = null
      }
      isAILoading.value = false
      aiError.value = err
    }
  )
}

// 表单数据
const formData = ref({
  nickname: '',
  gender: 'yin' as 'yin' | 'yang',
  isLunar: false,
  birthDate: '',
  birthTime: '',
  unknownTime: false,
  province: '',
  city: '',
  county: ''
})

// Options
const provinceOptions = computed(() => provinceData)
const cityOptions = computed(() => {
  if (!formData.value.province) return []
  return cityData.filter((c: any) => c.province === formData.value.province)
})
const countyOptions = computed(() => {
  if (cityOptions.value.length === 0) {
    if (!formData.value.province) return []
    return areaData.filter((a: any) => a.province === formData.value.province)
  }
  if (!formData.value.city) return []
  return areaData.filter((a: any) => a.city === formData.value.city && a.province === formData.value.province)
})

function handleProvinceChange() {
  formData.value.city = ''
  formData.value.county = ''
}

function handleCityChange() {
  formData.value.county = ''
}

// 加载消息
const loadingMessages = [
  "为你准确校对真太阳时......",
  "排列四柱干支，推演命盘......",
  "分析十神关系，推算大运......",
  "唤醒命理智慧，解读你的星命......"
]
const loadingMessageIndex = ref(0)

// 最大日期（今天）
const maxDate = computed(() => {
  return new Date().toISOString().split('T')[0]
})

// 五行柱状图数据
const wuXingBars = computed(() => {
  if (!baziResult.value) return []
  const s = baziResult.value.wuXingStats
  const max = Math.max(s.jin, s.mu, s.shui, s.huo, s.tu, 1)
  return [
    { label: '金', count: s.jin, pct: Math.round((s.jin / max) * 100), cls: 'wx-jin' },
    { label: '木', count: s.mu, pct: Math.round((s.mu / max) * 100), cls: 'wx-mu' },
    { label: '水', count: s.shui, pct: Math.round((s.shui / max) * 100), cls: 'wx-shui' },
    { label: '火', count: s.huo, pct: Math.round((s.huo / max) * 100), cls: 'wx-huo' },
    { label: '土', count: s.tu, pct: Math.round((s.tu / max) * 100), cls: 'wx-tu' },
  ]
})

// 返回首页
function goBack() {
  router.push('/dashboard')
}

// 处理未知时间复选框
function handleUnknownTimeChange() {
  if (formData.value.unknownTime) {
    formData.value.birthTime = ''
  }
}

// 获取四柱颜色 class
function getPillarColorClass(wuXing: string): string {
  const map: Record<string, string> = {
    '金': 'pillar-metal', '木': 'pillar-wood',
    '水': 'pillar-water', '火': 'pillar-fire', '土': 'pillar-earth'
  }
  return map[wuXing] || 'pillar-earth'
}

// 开始分析
async function handleStart() {
  // 验证表单
  const needsCity = cityOptions.value.length > 0;
  const needsCounty = countyOptions.value.length > 0;
  if (!formData.value.nickname || !formData.value.birthDate || 
      (!formData.value.birthTime && !formData.value.unknownTime) || 
      !formData.value.province || 
      (needsCity && !formData.value.city) || 
      (needsCounty && !formData.value.county)) {
    error.value = "哦，我在星盘里找不到你的出生坐标，请填满它~"
    return
  }
  
  error.value = ''
  
  // 检查墨币价格
  const priceInfo = await checkPrice('bazi_basic')
  
  if (!priceInfo) {
    error.value = '无法获取功能价格，请稍后重试'
    return
  }
  
  // 如果是免费功能，直接开始
  if (priceInfo.is_free) {
    startBaziCalculation()
    return
  }
  
  // 显示墨币确认对话框
  inkCoinPriceInfo.value = priceInfo
  showInkCoinDialog.value = true
}

// 确认消费墨币后开始计算
async function handleInkCoinConfirm() {
  if (!inkCoinPriceInfo.value) return
  
  // 消费墨币
  const result = await consumeCoins('bazi_basic', {
    detail: `${formData.value.nickname}的八字排盘`
  })
  
  if (!result) {
    error.value = '消费失败，请稍后重试'
    showInkCoinDialog.value = false
    return
  }
  
  if (!result.success) {
    error.value = result.message
    showInkCoinDialog.value = false
    return
  }
  
  // 消费成功，关闭对话框，开始计算
  showInkCoinDialog.value = false
  startBaziCalculation()
}

// 取消消费
function handleInkCoinCancel() {
  showInkCoinDialog.value = false
  inkCoinPriceInfo.value = null
}

// 实际的八字计算逻辑
function startBaziCalculation() {
  appState.value = 'loading'
  loadingMessageIndex.value = 0
  
  // 计算八字
  try {
    const genderNum = formData.value.gender === 'yang' ? 1 : 0
    baziResult.value = calculateBazi(
      formData.value.birthDate,
      formData.value.unknownTime ? '' : formData.value.birthTime,
      formData.value.isLunar,
      genderNum
    )
    if (baziResult.value && baziResult.value.dayMasterWuXing) {
      localStorage.setItem('soul_badge_bazi', baziResult.value.dayMasterWuXing)
    }
  } catch (err) {
    console.error('八字计算失败:', err)
    error.value = '八字计算出错，请检查输入的日期和时间'
    appState.value = 'input'
    return
  }
  
  // 加载消息轮播
  const messageInterval = setInterval(() => {
    loadingMessageIndex.value++
    if (loadingMessageIndex.value >= loadingMessages.length) {
      clearInterval(messageInterval)
      setTimeout(() => {
        appState.value = 'report'
        // 进入报告后自动触发 AI 解读
        setTimeout(() => {
          startAIInterpretation()
        }, 500)
      }, 1500)
    }
  }, 2000)
}

// Re-entry detection on mount
onMounted(async () => {
  try {
    const checkRes = await api.metaphysics.checkSoulReport('bazi')
    if (checkRes.ok && (checkRes.data as any)?.exists) {
      existingBadgeLabel.value = (checkRes.data as any).badge_label || '命'
      showReentryModal.value = true
    }
  } catch (err) {
    console.log('[BaZi] Re-entry check failed:', err)
  }
})
</script>


<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600&display=swap');

.bazi-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e8eef5 100%);
  font-family: 'Noto Sans SC', sans-serif;
  position: relative;
  overflow-x: hidden;
}

/* 返回按钮 */
.back-btn {
  position: fixed;
  top: 2rem;
  left: 2rem;
  z-index: 100;
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(226, 232, 240, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #475569;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 1);
  transform: translateX(-4px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.back-btn svg {
  width: 1.25rem;
  height: 1.25rem;
}

/* 背景装饰 */
.bg-decorations {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.bg-blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.3;
  animation: float 20s ease-in-out infinite;
}

.bg-blob-1 {
  width: 400px;
  height: 400px;
  background: linear-gradient(135deg, #a78bfa 0%, #ec4899 100%);
  top: -100px;
  right: -100px;
  animation-delay: 0s;
}

.bg-blob-2 {
  width: 500px;
  height: 500px;
  background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
  bottom: -150px;
  left: -150px;
  animation-delay: -10s;
}

@keyframes float {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(30px, -30px) scale(1.1); }
  66% { transform: translate(-20px, 20px) scale(0.9); }
}

/* 主内容区 */
.main-content {
  position: relative;
  z-index: 1;
  padding: 3rem 1.5rem;
  max-width: 42rem;
  margin: 0 auto;
}

/* ========== 输入界面样式 ========== */
.input-view {
  animation: fadeInUp 0.6s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.header-text {
  text-align: center;
  margin-bottom: 2.5rem;
}

.title {
  font-size: 1.5rem;
  font-weight: 500;
  color: #1e293b;
  letter-spacing: -0.025em;
  line-height: 1.4;
  margin-bottom: 0.75rem;
}

.subtitle {
  color: #64748b;
  font-size: 1.125rem;
}

.description {
  font-size: 0.875rem;
  color: #64748b;
  font-weight: 300;
}

.form-card {
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(40px);
  border-radius: 1.5rem;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-label {
  display: block;
  font-size: 0.875rem;
  font-weight: 500;
  color: #334155;
  margin-bottom: 0.5rem;
}

.label-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.label-hint {
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 400;
}

.form-input {
  width: 100%;
  padding: 0.75rem 1rem;
  border-radius: 1rem;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid #e2e8f0;
  font-size: 0.875rem;
  color: #334155;
  transition: all 0.2s;
}

.form-input:focus {
  outline: none;
  border-color: #cbd5e1;
  background: rgba(255, 255, 255, 0.8);
  box-shadow: 0 0 0 3px rgba(203, 213, 225, 0.2);
}

.form-input::placeholder {
  color: #94a3b8;
}

.form-input.disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.input-with-icon {
  position: relative;
}

.input-icon {
  position: absolute;
  left: 1rem;
  top: 50%;
  transform: translateY(-50%);
  width: 1.25rem;
  height: 1.25rem;
  color: #94a3b8;
  pointer-events: none;
}

.form-input.with-icon {
  padding-left: 3rem;
}

.form-select {
  width: 100%;
  padding: 0.75rem 1rem;
  border-radius: 1rem;
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid #e2e8f0;
  font-size: 0.875rem;
  color: #334155;
  transition: all 0.2s;
  appearance: none;
  cursor: pointer;
}

.form-select.with-icon {
  padding-left: 3rem;
}

.form-select:focus {
  outline: none;
  border-color: #cbd5e1;
  background: rgba(255, 255, 255, 0.8);
  box-shadow: 0 0 0 3px rgba(203, 213, 225, 0.2);
}

/* 性别按钮 */
.gender-buttons {
  display: flex;
  gap: 1rem;
}

.gender-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.75rem;
  border-radius: 1rem;
  border: 1px solid #e2e8f0;
  background: rgba(255, 255, 255, 0.5);
  color: #64748b;
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.gender-btn:hover {
  background: rgba(255, 255, 255, 0.8);
}

.gender-btn.active {
  background: #1e293b;
  color: white;
  border-color: #1e293b;
  box-shadow: 0 4px 12px rgba(30, 41, 59, 0.2);
}

.gender-icon {
  width: 1rem;
  height: 1rem;
  border-radius: 50%;
  border: 2px solid currentColor;
  display: flex;
  align-items: center;
  justify-content: center;
}

.gender-dot {
  width: 0.375rem;
  height: 0.375rem;
  border-radius: 50%;
  background: currentColor;
}

.gender-btn.active .gender-dot {
  width: 0.5rem;
  height: 0.5rem;
}

/* 日历切换 */
.calendar-toggle {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  background: #f1f5f9;
  padding: 0.25rem;
  border-radius: 9999px;
}

.toggle-btn {
  padding: 0.25rem 0.75rem;
  font-size: 0.75rem;
  font-weight: 500;
  border-radius: 9999px;
  transition: all 0.2s;
  color: #64748b;
  background: transparent;
  border: none;
  cursor: pointer;
}

.toggle-btn.active {
  background: white;
  color: #1e293b;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

/* 出生地输入 */
.location-inputs {
  display: flex;
  gap: 0.75rem;
}

.location-inputs > * {
  flex: 1;
}

/* 复选框 */
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.5rem;
  cursor: pointer;
  width: fit-content;
  font-size: 0.75rem;
  color: #64748b;
}

.checkbox {
  width: 1rem;
  height: 1rem;
  border-radius: 0.25rem;
  border: 1px solid #cbd5e1;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}

.checkbox-label:hover .checkbox {
  border-color: #94a3b8;
}

.checkbox.checked {
  background: #1e293b;
  border-color: #1e293b;
}

.check-icon {
  width: 0.75rem;
  height: 0.75rem;
  color: white;
  stroke-width: 3;
}

.hidden-checkbox {
  display: none;
}

/* 错误提示 */
.error-message {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  padding: 0.75rem;
  border-radius: 0.75rem;
  background: #fef2f2;
  color: #f43f5e;
  font-size: 0.875rem;
  margin-bottom: 1rem;
  animation: shake 0.5s ease-in-out;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  75% { transform: translateX(5px); }
}

.error-icon {
  width: 1rem;
  height: 1rem;
  flex-shrink: 0;
  margin-top: 0.125rem;
}

/* 提交按钮 */
.submit-btn {
  width: 100%;
  padding: 1rem;
  border-radius: 1rem;
  background: #1e293b;
  color: white;
  font-weight: 500;
  box-shadow: 0 10px 25px rgba(30, 41, 59, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  cursor: pointer;
  border: none;
  transition: all 0.3s;
}

.submit-btn:hover {
  background: #0f172a;
  transform: scale(1.02);
}

.submit-btn:active {
  transform: scale(0.98);
}

.btn-icon {
  width: 1.25rem;
  height: 1.25rem;
}

/* ========== 加载界面样式 ========== */
.loading-view {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  padding: 1.5rem;
  animation: fadeIn 0.5s ease-out;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.loading-animation {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 3rem;
}

.astrolabe {
  position: relative;
  width: 12rem;
  height: 12rem;
}

.orbit {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 1px solid rgba(226, 232, 240, 0.5);
}

.orbit-1 {
  animation: rotate 20s linear infinite;
}

.orbit-2 {
  inset: 1rem;
  border-style: dashed;
  border-color: rgba(203, 213, 225, 0.3);
  animation: rotate 15s linear infinite reverse;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.core-ink {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ink-blur {
  position: absolute;
  width: 4rem;
  height: 4rem;
  border-radius: 50%;
  background: #1e293b;
  filter: blur(40px);
  opacity: 0.5;
  animation: pulse 4s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.5; }
  50% { transform: scale(1.2); opacity: 0.8; }
}

.ink-center {
  position: relative;
  width: 3rem;
  height: 3rem;
  border-radius: 50%;
  background: #1e293b;
  box-shadow: 0 8px 32px rgba(30, 41, 59, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: breathe 2s ease-in-out infinite;
}

@keyframes breathe {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.ink-light {
  width: 1rem;
  height: 1rem;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  filter: blur(4px);
}

.orbiting-dot {
  position: absolute;
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: #94a3b8;
  top: 0;
  left: calc(50% - 0.25rem);
  transform-origin: 0.25rem 6rem;
}

.dot-1 {
  animation: orbit 8s linear infinite;
}

.dot-2 {
  animation: orbit 10s linear infinite;
  animation-delay: 0.5s;
}

.dot-3 {
  animation: orbit 12s linear infinite;
  animation-delay: 1s;
}

.dot-4 {
  animation: orbit 14s linear infinite;
  animation-delay: 1.5s;
}

@keyframes orbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.loading-messages {
  height: 2rem;
  position: relative;
  width: 100%;
  max-width: 24rem;
  text-align: center;
}

.loading-message {
  position: absolute;
  inset: 0;
  color: #64748b;
  font-weight: 500;
  letter-spacing: 0.05em;
}

.fade-enter-active, .fade-leave-active {
  transition: all 0.5s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* ========== 报告界面样式 ========== */
.report-view {
  animation: fadeInUp 0.6s ease-out;
}

.report-header {
  text-align: center;
  margin-bottom: 3rem;
}

.report-main-title {
  font-size: 1.875rem;
  font-weight: 500;
  color: #1e293b;
  letter-spacing: -0.025em;
  margin-bottom: 0.5rem;
}

.report-subtitle {
  color: #64748b;
  font-weight: 300;
}

.report-section {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(40px);
  border-radius: 1.5rem;
  padding: 2rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  border: 1px solid rgba(226, 232, 240, 0.5);
  margin-bottom: 2rem;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.section-icon {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  background: #f1f5f9;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.section-icon svg {
  width: 1.25rem;
  height: 1.25rem;
  color: #64748b;
}

.section-icon.heart-icon {
  background: #fef2f2;
}

.section-icon.heart-icon svg {
  color: #f43f5e;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 500;
  color: #1e293b;
}

.section-subtitle {
  font-size: 0.875rem;
  color: #94a3b8;
  font-style: italic;
  margin-bottom: 1.5rem;
}

/* 报告元信息 */
.report-meta {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-top: 0.75rem;
}

.report-meta span {
  font-size: 0.8rem;
  color: #94a3b8;
  background: #f1f5f9;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
}

/* ======= 八字表格 ======= */
.bazi-table {
  border-radius: 1rem;
  overflow-x: auto;
  border: 1px solid #e2e8f0;
  margin-bottom: 1.5rem;
}

.bazi-row {
  display: grid;
  grid-template-columns: 60px repeat(4, 1fr);
  border-bottom: 1px solid #f1f5f9;
}

.bazi-row:last-child {
  border-bottom: none;
}

.bazi-header-row {
  background: #f8fafc;
}

.bazi-cell {
  padding: 0.6rem 0.4rem;
  text-align: center;
  font-size: 0.85rem;
  color: #475569;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-right: 1px solid #f1f5f9;
}

.bazi-cell:last-child {
  border-right: none;
}

.bazi-col-header {
  font-weight: 600;
  color: #1e293b;
  font-size: 0.9rem;
}

.bazi-row-label {
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 500;
  background: #fafbfc;
}

.bazi-gan, .bazi-zhi {
  font-weight: 700;
  font-size: 1rem;
}

.gan-char, .zhi-char {
  font-size: 1.3rem;
  line-height: 1.2;
}

.gan-wx {
  font-size: 0.65rem;
  opacity: 0.7;
  margin-top: 2px;
}

.bazi-shishen {
  font-size: 0.75rem;
  color: #7c3aed;
}

.bazi-hide {
  font-size: 0.7rem;
  color: #64748b;
}

.bazi-nayin {
  font-size: 0.7rem;
  color: #94a3b8;
}

.bazi-dishi {
  font-size: 0.75rem;
  color: #059669;
}

/* 五行颜色 */
.pillar-wood { color: #15803d; }
.pillar-fire { color: #dc2626; }
.pillar-water { color: #2563eb; }
.pillar-metal { color: #b45309; }
.pillar-earth { color: #a16207; }

/* 日主信息 */
.day-master-info {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.75rem;
  background: #f8fafc;
  border-radius: 0.75rem;
  margin-bottom: 1.5rem;
}

.dm-label {
  font-size: 0.9rem;
  color: #64748b;
}

.dm-value {
  font-size: 1.1rem;
  font-weight: 600;
}

/* ======= 五行统计 ======= */
.wuxing-stats {
  margin-top: 0.5rem;
}

.stats-title {
  font-size: 0.9rem;
  font-weight: 500;
  color: #475569;
  margin-bottom: 1rem;
}

.wx-bars {
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
}

.wx-bar-row {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.wx-label {
  width: 1.5rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: #475569;
  text-align: center;
}

.wx-bar-track {
  flex: 1;
  height: 1.2rem;
  background: #f1f5f9;
  border-radius: 9999px;
  overflow: hidden;
}

.wx-bar-fill {
  height: 100%;
  border-radius: 9999px;
  transition: width 1s ease-out;
}

.wx-jin { background: linear-gradient(90deg, #f59e0b, #d97706); }
.wx-mu { background: linear-gradient(90deg, #22c55e, #16a34a); }
.wx-shui { background: linear-gradient(90deg, #3b82f6, #2563eb); }
.wx-huo { background: linear-gradient(90deg, #ef4444, #dc2626); }
.wx-tu { background: linear-gradient(90deg, #eab308, #ca8a04); }

.wx-count {
  width: 1.5rem;
  font-size: 0.8rem;
  color: #94a3b8;
  text-align: center;
}

/* ======= 命理信息 ======= */
.mingli-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.mingli-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem;
  background: #f8fafc;
  border-radius: 1rem;
  border: 1px solid #e2e8f0;
}

.mingli-label {
  font-size: 0.75rem;
  color: #94a3b8;
  font-weight: 500;
}

.mingli-value {
  font-size: 1.3rem;
  font-weight: 700;
  color: #1e293b;
}

.direction-info {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.dir-item {
  font-size: 0.8rem;
  color: #64748b;
  background: #f8fafc;
  padding: 0.4rem 0.8rem;
  border-radius: 0.5rem;
  border: 1px solid #f1f5f9;
}

.dir-label {
  font-weight: 500;
  color: #475569;
}

/* ======= 大运排盘 ======= */
.dayun-qiyun {
  font-size: 0.9rem;
  color: #7c3aed;
  font-weight: 500;
  margin-bottom: 1rem;
}

.dayun-timeline {
  display: flex;
  gap: 0.75rem;
  overflow-x: auto;
  padding-bottom: 0.5rem;
  -webkit-overflow-scrolling: touch;
}

.dayun-card {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  padding: 0.75rem 1rem;
  background: #f8fafc;
  border-radius: 0.75rem;
  border: 1px solid #e2e8f0;
  min-width: 80px;
  transition: all 0.2s;
}

.dayun-card:hover {
  border-color: #7c3aed;
  background: #faf5ff;
}

.dayun-age {
  font-size: 0.7rem;
  color: #94a3b8;
}

.dayun-ganzhi {
  font-size: 1.2rem;
  font-weight: 700;
  color: #1e293b;
}

.dayun-year {
  font-size: 0.65rem;
  color: #cbd5e1;
}

/* 文本内容 */
.prose-content {
  font-size: 0.875rem;
  line-height: 1.7;
  color: #64748b;
}

.prose-content p {
  margin: 0;
}

.highlight {
  font-weight: 500;
  color: #1e293b;
  background: #f1f5f9;
  padding: 0.125rem 0.5rem;
  border-radius: 0.25rem;
}

/* 洞察卡片 */
.insight-cards {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.insight-card {
  background: #f8fafc;
  border-radius: 1rem;
  padding: 1.25rem;
  border: 1px solid #f1f5f9;
}

.insight-title {
  font-size: 0.875rem;
  font-weight: 500;
  color: #1e293b;
  margin-bottom: 0.5rem;
}

.insight-text {
  font-size: 0.875rem;
  line-height: 1.7;
  color: #64748b;
  margin: 0;
}

/* 报告页脚 */
.report-footer {
  padding-top: 2rem;
  padding-bottom: 3rem;
  text-align: center;
}

.disclaimer {
  font-size: 0.75rem;
  color: #94a3b8;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.375rem;
  margin: 0;
}

.disclaimer-icon {
  width: 0.75rem;
  height: 0.75rem;
}

/* 响应式 */
@media (max-width: 640px) {
  .main-content {
    padding: 2rem 1rem;
  }

  .title {
    font-size: 1.25rem;
  }

  .subtitle {
    font-size: 1rem;
  }

  .mingli-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .bazi-cell {
    padding: 0.4rem 0.2rem;
    font-size: 0.75rem;
  }

  .gan-char, .zhi-char {
    font-size: 1rem;
  }

  .location-inputs {
    flex-direction: column;
  }

  .back-btn {
    top: 1rem;
    left: 1rem;
  }

  .dayun-card {
    min-width: 70px;
    padding: 0.5rem 0.75rem;
  }
}
/* ========== AI 解读样式 ========== */

/* AI section 标题行 */
.ai-section-title-wrap {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.ai-badge {
  font-size: 0.7rem;
  font-weight: 600;
  color: #7c3aed;
  background: linear-gradient(135deg, rgba(124, 58, 237, 0.1), rgba(236, 72, 153, 0.1));
  border: 1px solid rgba(124, 58, 237, 0.25);
  border-radius: 9999px;
  padding: 0.2rem 0.65rem;
  letter-spacing: 0.03em;
}

.ai-icon {
  background: linear-gradient(135deg, #7c3aed 0%, #ec4899 100%);
  color: white !important;
  border: none !important;
}

/* AI 加载条 */
.ai-loading-wrap {
  margin-bottom: 1.5rem;
}

.ai-loading-bar {
  height: 3px;
  background: linear-gradient(90deg, #a78bfa, #ec4899, #a78bfa);
  background-size: 200% 100%;
  border-radius: 9999px;
  animation: ai-bar-move 1.8s linear infinite;
  margin-bottom: 0.75rem;
}

@keyframes ai-bar-move {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.ai-loading-text {
  font-size: 0.8125rem;
  color: #7c3aed;
  text-align: center;
  margin: 0;
  animation: fade-pulse 2s ease-in-out infinite;
}

@keyframes fade-pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

/* AI 错误 */
.ai-error {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  padding: 0.875rem 1rem;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 0.875rem;
  color: #dc2626;
  font-size: 0.875rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}

.ai-error-icon {
  width: 1rem;
  height: 1rem;
  flex-shrink: 0;
}


/* AI 维度容器 */
.ai-dimensions {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* 维度卡片 */
.ai-dim-card {
  border-radius: 1rem;
  border: 1px solid #e2e8f0;
  background: #f8fafc;
  overflow: hidden;
  transition: box-shadow 0.3s ease, border-color 0.3s ease;
}

.ai-dim-card.active {
  border-color: rgba(124, 58, 237, 0.2);
  box-shadow: 0 2px 12px rgba(124, 58, 237, 0.08);
  background: white;
}

.ai-dim-header {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  padding: 0.875rem 1rem 0.625rem;
  border-bottom: 1px solid #f1f5f9;
}

.ai-dim-card.active .ai-dim-header {
  border-bottom-color: rgba(124, 58, 237, 0.1);
  background: linear-gradient(135deg, rgba(124, 58, 237, 0.03), rgba(236, 72, 153, 0.03));
}

.ai-dim-emoji {
  font-size: 1.125rem;
  line-height: 1;
}

.ai-dim-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: #334155;
  margin: 0;
}

.ai-dim-card.active .ai-dim-title {
  color: #1e293b;
}

.ai-dim-body {
  padding: 0.875rem 1rem;
}

.ai-dim-text {
  font-size: 0.875rem;
  line-height: 1.85;
  color: #475569;
  white-space: pre-wrap;
  animation: text-fade-in 0.4s ease-out;
}

@keyframes text-fade-in {
  from { opacity: 0; transform: translateY(4px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 骨架屏 */
.ai-skeleton {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.sk-line {
  height: 0.75rem;
  border-radius: 9999px;
  background: linear-gradient(90deg, #f1f5f9 25%, #e2e8f0 50%, #f1f5f9 75%);
  background-size: 200% 100%;
  animation: skeleton-shimmer 1.5s ease-in-out infinite;
}

.sk-short {
  width: 60%;
}

@keyframes skeleton-shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* ========== Re-entry Modal ========== */
.reentry-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.35);
  backdrop-filter: blur(4px);
}
.reentry-modal {
  background: white;
  border-radius: 1.5rem;
  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.25);
  padding: 2rem;
  max-width: 22rem;
  margin: 0 1rem;
  text-align: center;
}
.reentry-emoji { font-size: 2.5rem; margin-bottom: 1rem; }
.reentry-title { font-size: 1.25rem; font-weight: 700; color: #1f2937; margin-bottom: 0.5rem; }
.reentry-badge { color: #6b7280; margin-bottom: 0.25rem; }
.reentry-badge span { font-weight: 700; color: #059669; }
.reentry-hint { font-size: 0.875rem; color: #9ca3af; margin-bottom: 1.5rem; }
.reentry-actions { display: flex; flex-direction: column; gap: 0.75rem; }
.reentry-btn-primary {
  width: 100%; padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #059669, #047857);
  color: white; font-weight: 700; border-radius: 0.75rem;
  border: none; cursor: pointer; transition: all 0.2s;
}
.reentry-btn-primary:hover { filter: brightness(1.1); }
.reentry-btn-secondary {
  width: 100%; padding: 0.75rem 1.5rem;
  background: #f3f4f6; color: #4b5563; font-weight: 500;
  border-radius: 0.75rem; border: none; cursor: pointer;
}
.reentry-btn-secondary:hover { background: #e5e7eb; }

/* Fade transition */
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

/* === Direction A: Song-Dynasty Editorial Scroll Override === */
.bazi-container {
  background: var(--bg-canvas, #f6f3ec);
  background-image: radial-gradient(rgba(31, 35, 38, 0.025) 1px, transparent 0);
  background-size: 24px 24px;
  font-family: var(--font-sans-clean);
  color: var(--text-primary, #1f2326);
}
.bg-blob-1 {
  background: radial-gradient(circle, rgba(79, 114, 103, 0.16) 0%, transparent 70%);
  opacity: 0.6;
}
.bg-blob-2 {
  background: radial-gradient(circle, rgba(181, 133, 59, 0.14) 0%, transparent 70%);
  opacity: 0.6;
}
.back-btn {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.18));
  color: var(--text-primary, #1f2326);
}
.back-btn:hover {
  background: var(--bg-subtle, #efeae0);
  box-shadow: var(--shadow-scroll);
}
.page-title,
.section-title,
.card-title {
  font-family: var(--font-serif-ink);
  color: var(--text-primary, #1f2326);
}
.input-card,
.chart-card,
.result-card,
.analysis-card,
.bazi-card {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  box-shadow: var(--shadow-scroll);
}
.submit-btn,
.calculate-btn,
.ai-btn {
  background: var(--brand-seal, #b8433e);
  color: #fcfbf8;
}
.submit-btn:hover,
.calculate-btn:hover,
.ai-btn:hover {
  background: var(--brand-seal-hover, #9c3530);
}

/* === Mobile 375px Adaptation === */
@media (max-width: 640px) {
  .main-content {
    padding-top: 4.5rem !important;
  }
}

/* === Direction 1: Song-Dynasty Four-Pillar Manuscript === */
.bazi-header-seal,
.bazi-modal-seal {
  font-size: 11px;
  padding: 3px 8px;
  margin-bottom: 0.65rem;
}
.header-text .title {
  font-family: var(--font-serif-ink);
  color: var(--text-primary, #1f2326);
  letter-spacing: 0.14em;
}
.header-text .description {
  color: var(--text-muted, #757c82);
}
.form-card {
  background: var(--bg-surface, #fcfbf8) !important;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14)) !important;
  box-shadow: var(--shadow-scroll) !important;
  border-radius: 18px !important;
}
.form-label {
  font-family: var(--font-serif-ink);
  color: var(--text-primary, #1f2326) !important;
}
.form-input {
  background: var(--bg-canvas, #f6f3ec) !important;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16)) !important;
  color: var(--text-primary, #1f2326) !important;
}
.form-input:focus {
  border-color: var(--brand-celadon, #4f7267) !important;
  background: var(--bg-surface, #fcfbf8) !important;
}
.gender-btn.active,
.toggle-btn.active {
  background: var(--brand-celadon, #4f7267) !important;
  color: #fcfbf8 !important;
  border-color: var(--brand-celadon, #4f7267) !important;
}
.reentry-modal {
  background: var(--bg-surface, #fcfbf8) !important;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16)) !important;
}
.reentry-btn-primary {
  background: var(--brand-seal, #b8433e) !important;
  color: #fcfbf8 !important;
}
</style>
