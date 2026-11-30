<template>
  <div class="nine-numbers-container">
    <!-- 墨币确认对话框 -->
    <InkCoinConfirmDialog
      v-if="showInkCoinDialog && inkCoinPriceInfo"
      :is-open="showInkCoinDialog"
      :feature-key="'numerology_basic'"
      :feature-name="inkCoinPriceInfo.feature_name"
      :price="inkCoinPriceInfo.price"
      :original-price="inkCoinPriceInfo.original_price"
      :current-balance="inkCoinPriceInfo.current_balance"
      :description="'根据生日计算生命密码，了解数字能量'"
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

    <div class="content-wrapper">
      <!-- Re-entry Detection Modal -->
      <transition name="fade">
        <div v-if="showReentryModal" class="nn-modal-overlay">
          <div class="nn-modal-card">
            <span class="song-seal nn-modal-seal">洛书已录</span>
            <h3 class="nn-modal-title">你已完成过灵宫九数</h3>
            <p class="nn-modal-badge">主命数：<span>{{ existingBadgeLabel }}</span></p>
            <p class="nn-modal-hint">重新解封将覆盖原有报告</p>
            <div class="nn-modal-actions">
              <button type="button" @click="router.push('/profile')" class="nn-btn-primary">前往藏经阁查看报告</button>
              <button type="button" @click="showReentryModal = false" class="nn-btn-secondary">重新解封命数</button>
            </div>
          </div>
        </div>
      </transition>

      <!-- Lo-Shu Nine Palace Entry Header -->
      <div v-if="!showResults && !isLoading" class="mascot-header">
        <div class="loshu-emblem" aria-hidden="true">
          <svg viewBox="0 0 88 88" fill="none" stroke="currentColor" class="loshu-svg">
            <rect x="8" y="8" width="72" height="72" rx="8" stroke-width="1.4" />
            <line x1="32" y1="8" x2="32" y2="80" stroke-width="1" stroke-opacity="0.45" />
            <line x1="56" y1="8" x2="56" y2="80" stroke-width="1" stroke-opacity="0.45" />
            <line x1="8" y1="32" x2="80" y2="32" stroke-width="1" stroke-opacity="0.45" />
            <line x1="8" y1="56" x2="80" y2="56" stroke-width="1" stroke-opacity="0.45" />
            <circle cx="44" cy="44" r="10" stroke-width="1.4" />
            <text x="44" y="48" text-anchor="middle" font-size="12" fill="currentColor" stroke="none" font-family="serif">九</text>
          </svg>
        </div>

        <div class="nn-masthead">
          <span class="song-seal nn-seal-tag">洛书问命</span>
          <h1 class="nn-title">灵宫九数</h1>
          <p class="nn-subtitle">以生辰年月日推演生命主命数与九宫能量图谱</p>
        </div>

        <!-- Date Input -->
        <div class="date-input-container">
          <input
            v-model="year"
            type="number"
            placeholder="出生年 YYYY"
            class="date-input date-input-year"
            :disabled="isLoading"
          />
          <input
            v-model="month"
            type="number"
            placeholder="月 MM"
            class="date-input date-input-month"
            :disabled="isLoading"
            min="1"
            max="12"
          />
          <input
            v-model="day"
            type="number"
            placeholder="日 DD"
            class="date-input date-input-day"
            :disabled="isLoading"
            min="1"
            max="31"
          />
        </div>

        <!-- Unlock Button -->
        <button
          type="button"
          class="unlock-btn"
          :disabled="!canUnlock || isLoading"
          @click="handleUnlock"
        >
          <span v-if="isLoading" class="loading-spinner"></span>
          <span v-else>启封九宫命数</span>
        </button>
      </div>

      <!-- Loading Animation Phase -->
      <div v-if="isLoading" class="loading-phase">
        <div class="loading-blobs">
          <div class="blob blob-gold"></div>
          <div class="blob blob-pink"></div>
          <div class="blob blob-purple"></div>
        </div>
        <div class="loading-glass-card">
          <div class="loading-card-content">
            <svg class="loading-star" width="48" height="48" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L13.5 9.5L21 11L13.5 12.5L12 20L10.5 12.5L3 11L10.5 9.5L12 2Z" fill="#F9D4A1"/>
            </svg>
            <p class="loading-sense-text">正在感知能量波动<span class="typing-dots"></span></p>
          </div>
          <div class="loading-progress-bar">
            <div class="loading-progress-fill" :style="{ width: loadingProgress + '%' }"></div>
          </div>
        </div>
      </div>

      <!-- Results Section -->
      <div v-if="showResults && insights" class="results-section">
        <!-- Soul Card -->
        <div class="soul-card">
          <div class="soul-card-inner" :style="soulCardStyle">
            <div class="glass-reflection"></div>
            <div class="soul-content">
              <span class="soul-number">{{ displayNumber }}</span>
              <div class="soul-title-badge">
                <span class="soul-title-text">{{ insights.coreTitle }}</span>
              </div>
              <!-- Master Number Badge -->
              <div v-if="isMasterNumber" class="master-badge">
                <span class="master-badge-icon">👑</span>
                <span class="master-badge-text">特殊灵魂 · {{ rawLifePath }}</span>
              </div>
              <!-- Five Element Badge -->
              <div v-if="elementInfo" class="element-badge" :style="{ borderColor: elementInfo.lucky_color + '80' }">
                <span class="element-icon" :style="{ color: elementInfo.lucky_color }">{{ elementInfo.element }}</span>
                <span class="element-star">{{ elementInfo.star_name }}</span>
                <span class="element-disc">{{ elementInfo.disc }}</span>
              </div>
            </div>
            <div class="soul-decorations">
              <div class="soul-deco-item">🌟</div>
              <div class="soul-deco-item">🔮</div>
              <div class="soul-deco-item">✨</div>
            </div>
          </div>
        </div>

        <!-- Momo Voice -->
        <div class="momo-voice-section">
          <div class="momo-avatar">🐙</div>
          <div class="momo-bubble">
            <p class="momo-text">{{ insights.momoVoice }}</p>
          </div>
        </div>

        <!-- Keywords -->
        <div class="keywords-section">
          <div class="keyword-tag" v-for="(keyword, idx) in insights.keywords" :key="idx">
            {{ keyword }}
          </div>
        </div>

        <!-- Personality Highlight -->
        <div class="content-card">
          <h3 class="card-title">✨ 你的光芒</h3>
          <p class="card-text">{{ insights.personality.highlight }}</p>
        </div>

        <!-- Personality Shadow -->
        <div class="content-card shadow-card">
          <h3 class="card-title">🌑 阴影面</h3>
          <p class="card-text">{{ insights.personality.shadow }}</p>
        </div>

        <!-- Career Guide -->
        <div class="content-card career-card">
          <h3 class="card-title">💼 职业指南</h3>
          <p class="card-text">{{ insights.careerGuide.advice }}</p>
          <div class="career-roles">
            <div class="roles-label">✨ 最佳角色</div>
            <p class="roles-text">{{ insights.careerGuide.bestRoles }}</p>
          </div>
          <div class="momo-tip-box">
            <span class="tip-icon">💡</span>
            <p class="tip-text">{{ insights.careerGuide.momoTip }}</p>
          </div>
        </div>

        <!-- Love Insight -->
        <div class="content-card love-card">
          <h3 class="card-title">❤️ 爱情洞察</h3>
          <p class="card-text">{{ insights.loveInsight.view }}</p>
          <div class="love-mode">
            <div class="mode-label">💕 相处模式</div>
            <p class="mode-text">{{ insights.loveInsight.mode }}</p>
          </div>
          <div class="momo-tip-box">
            <span class="tip-icon">💡</span>
            <p class="tip-text">{{ insights.loveInsight.momoTip }}</p>
          </div>
        </div>

        <!-- Energy Grid -->
        <div class="energy-grid-section">
          <h3 class="section-title">⚡️ 能量九宫格</h3>
          <p class="grid-description">你的生日数字在九宫格中的分布，揭示了你的能量特质</p>
          <div class="energy-grid-wrapper">
            <svg class="connection-lines">
              <!-- SVG filter for glow effect -->
              <defs>
                <filter id="glow-talent" x="-50%" y="-50%" width="200%" height="200%">
                  <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
                <filter id="glow-warning" x="-50%" y="-50%" width="200%" height="200%">
                  <feGaussianBlur in="SourceGraphic" stdDeviation="2" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
              </defs>
              <!-- Talent lines with glow -->
              <line v-if="hasLine(1, 2, 3)" x1="16%" y1="16%" x2="84%" y2="16%" stroke="#4CAF50" stroke-width="8" stroke-linecap="round" opacity="0.6" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(4, 5, 6)" x1="16%" y1="50%" x2="84%" y2="50%" stroke="#FFC107" stroke-width="8" stroke-linecap="round" opacity="0.6" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(7, 8, 9)" x1="16%" y1="84%" x2="84%" y2="84%" stroke="#FFD700" stroke-width="8" stroke-linecap="round" opacity="0.6" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(1, 5, 9)" x1="16%" y1="16%" x2="84%" y2="84%" stroke="#EF5350" stroke-width="8" stroke-linecap="round" opacity="0.6" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(3, 5, 7)" x1="84%" y1="16%" x2="16%" y2="84%" stroke="#42A5F5" stroke-width="8" stroke-linecap="round" opacity="0.6" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(1, 4, 7)" x1="16%" y1="16%" x2="16%" y2="84%" stroke="#66BB6A" stroke-width="6" stroke-linecap="round" opacity="0.5" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(2, 5, 8)" x1="50%" y1="16%" x2="50%" y2="84%" stroke="#E57373" stroke-width="6" stroke-linecap="round" opacity="0.5" class="glow-line talent-line" filter="url(#glow-talent)" />
              <line v-if="hasLine(3, 6, 9)" x1="84%" y1="16%" x2="84%" y2="84%" stroke="#A1887F" stroke-width="6" stroke-linecap="round" opacity="0.5" class="glow-line talent-line" filter="url(#glow-talent)" />
              <!-- Secondary lines (dashed) -->
              <line v-if="gridCounts[2] > 0 && gridCounts[4] > 0" x1="50%" y1="16%" x2="16%" y2="50%" stroke="#9C27B0" stroke-width="4" stroke-linecap="round" stroke-dasharray="8,6" opacity="0.4" />
              <line v-if="gridCounts[2] > 0 && gridCounts[6] > 0" x1="50%" y1="16%" x2="84%" y2="50%" stroke="#E91E63" stroke-width="4" stroke-linecap="round" stroke-dasharray="8,6" opacity="0.4" />
              <line v-if="gridCounts[4] > 0 && gridCounts[8] > 0" x1="16%" y1="50%" x2="50%" y2="84%" stroke="#FF5722" stroke-width="4" stroke-linecap="round" stroke-dasharray="8,6" opacity="0.4" />
              <line v-if="gridCounts[6] > 0 && gridCounts[8] > 0" x1="84%" y1="50%" x2="50%" y2="84%" stroke="#FF9800" stroke-width="4" stroke-linecap="round" stroke-dasharray="8,6" opacity="0.4" />
              <!-- Weakness arrow lines (red dashed warning) -->
              <line v-if="hasWeakLine(1, 5, 9)" x1="16%" y1="16%" x2="84%" y2="84%" stroke="#E53E3E" stroke-width="4" stroke-linecap="round" stroke-dasharray="6,8" opacity="0.4" class="weakness-line" filter="url(#glow-warning)" />
              <line v-if="hasWeakLine(2, 5, 8)" x1="50%" y1="16%" x2="50%" y2="84%" stroke="#E53E3E" stroke-width="4" stroke-linecap="round" stroke-dasharray="6,8" opacity="0.4" class="weakness-line" filter="url(#glow-warning)" />
              <line v-if="hasWeakLine(3, 6, 9)" x1="84%" y1="16%" x2="84%" y2="84%" stroke="#E53E3E" stroke-width="4" stroke-linecap="round" stroke-dasharray="6,8" opacity="0.4" class="weakness-line" filter="url(#glow-warning)" />
              <line v-if="hasWeakLine(4, 5, 6)" x1="16%" y1="50%" x2="84%" y2="50%" stroke="#E53E3E" stroke-width="4" stroke-linecap="round" stroke-dasharray="6,8" opacity="0.4" class="weakness-line" filter="url(#glow-warning)" />
              <line v-if="hasWeakLine(3, 5, 7)" x1="84%" y1="16%" x2="16%" y2="84%" stroke="#E53E3E" stroke-width="4" stroke-linecap="round" stroke-dasharray="6,8" opacity="0.4" class="weakness-line" filter="url(#glow-warning)" />
            </svg>
            <div class="energy-grid">
              <div 
                v-for="num in 9" 
                :key="num"
                class="grid-cell-wrapper"
                :class="{ flipped: flippedCells[num] }"
                @click="toggleFlip(num)"
              >
                <div class="grid-cell-inner">
                  <!-- Front Face -->
                  <div 
                    class="grid-cell grid-cell-front"
                    :class="{ active: gridCounts[num] > 0 }"
                  >
                    <span class="grid-number">{{ num }}</span>
                    <div v-if="gridCounts[num] > 0" class="grid-dots">
                      <div 
                        v-for="i in Math.min(gridCounts[num], 4)" 
                        :key="i"
                        class="grid-dot"
                        :style="{ backgroundColor: getElementColor(num) }"
                      ></div>
                      <div v-if="gridCounts[num] > 4" class="grid-dot grid-dot-extra"></div>
                    </div>
                    <span class="flip-hint">点击翻开</span>
                  </div>
                  <!-- Back Face -->
                  <div class="grid-cell grid-cell-back">
                    <template v-if="getAnalysisForNumber(num)">
                      <div class="back-header">
                        <span class="back-name">{{ getAnalysisForNumber(num).name }}</span>
                        <span class="back-status" :class="getAnalysisForNumber(num).statusClass">{{ getAnalysisForNumber(num).statusText }}</span>
                      </div>
                      <p class="back-desc">{{ getAnalysisForNumber(num).description }}</p>
                      <div v-if="getAnalysisForNumber(num).suggestion" class="back-suggestion">
                        <span>💡</span>
                        <span>{{ getAnalysisForNumber(num).suggestion }}</span>
                      </div>
                    </template>
                    <template v-else>
                      <span class="back-name">数字 {{ num }}</span>
                      <p class="back-desc">暂无分析</p>
                    </template>
                  </div>
                </div>
              </div>
            </div>
          </div>
          

        </div>

        <!-- Radar Chart -->
        <div class="radar-section">
          <h3 class="section-title">🕸️ 六维能量雷达</h3>
          <p class="radar-desc">基于洛书八大平面的多维能量可视化</p>
          <NineRadarChart :grid-counts="gridCounts" :primary-color="personalityThemes[displayNumber]?.primary || '#F59E0B'" />
          <div class="radar-legend">
            <span class="legend-item">横向：心智 · 情感 · 务实</span>
            <span class="legend-item">纵向：思想 · 意志 · 行动</span>
          </div>
        </div>

        <!-- Arrows (Special Lines) -->
        <div v-if="activeArrows.length > 0" class="arrows-section">
          <h3 class="section-title">🎯 你的特殊天赋线</h3>
          <div 
            v-for="arrow in activeArrows" 
            :key="arrow.id"
            class="arrow-card"
          >
            <div class="arrow-header">
              <span class="arrow-icon">⭐</span>
              <span class="arrow-name">{{ arrow.name }}</span>
            </div>
            <p class="arrow-talent">{{ arrow.talent }}</p>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ arrow.advice }}</p>
            </div>
          </div>
        </div>

        <!-- Secondary Lines -->
        <div v-if="secondaryLinesActive.length > 0" class="arrows-section">
          <h3 class="section-title">🔗 隐藏属性线</h3>
          <div 
            v-for="line in secondaryLinesActive" 
            :key="line.id"
            class="arrow-card secondary-line-card"
          >
            <div class="arrow-header">
              <span class="arrow-icon">🔮</span>
              <span class="arrow-name">{{ line.name }}</span>
              <span class="secondary-badge">隐藏</span>
            </div>
            <p class="arrow-talent">{{ line.talent }}</p>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ line.advice }}</p>
            </div>
          </div>
        </div>

        <!-- Special Patterns -->
        <div v-if="specialPatterns.length > 0" class="special-patterns-section">
          <h3 class="section-title">🌟 特殊格局</h3>
          <div 
            v-for="pattern in specialPatterns" 
            :key="pattern.id"
            class="pattern-card"
          >
            <div class="pattern-header">
              <span class="pattern-icon">{{ pattern.icon }}</span>
              <div class="pattern-title-group">
                <span class="pattern-name">{{ pattern.name }}</span>
                <span class="pattern-subtitle">{{ pattern.subtitle }}</span>
              </div>
              <span class="pattern-rarity">{{ pattern.rarity }}</span>
            </div>
            <p class="pattern-desc">{{ pattern.desc }}</p>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ pattern.advice }}</p>
            </div>
          </div>
        </div>


        <!-- Emotional Warnings -->
        <div v-if="emotionalWarnings.length > 0" class="warnings-section">
          <h3 class="section-title">🛡️ 心理能量预警</h3>
          <div 
            v-for="w in emotionalWarnings" 
            :key="w.type"
            class="warning-card"
            :class="w.type === 'depression' ? 'warning-depression' : 'warning-mania'"
          >
            <div class="warning-header">
              <span class="warning-icon">{{ w.icon }}</span>
              <span class="warning-name">{{ w.name }}</span>
            </div>
            <p class="warning-text">{{ w.warning_text }}</p>
            <div class="momo-tip-box">
              <span class="tip-icon">💙</span>
              <p class="tip-text">{{ w.advice }}</p>
            </div>
          </div>
        </div>

        <!-- Zero Count (Subconscious) -->
        <div v-if="zeroCount > 0" class="content-card">
          <h3 class="card-title">🌊 潜意识能量</h3>
          <div class="zero-info">
            <span class="zero-count">{{ zeroCount }}</span>
            <p class="zero-desc">你的生日中包含 {{ zeroCount }} 个0，代表着纯粹的直觉、好奇心与第六感。它作为底层的神经放大器，隐秘地影响着其他数字的能量流转。</p>
          </div>
        </div>

        <!-- Karmic Debt Numbers -->
        <div v-if="karmicDebts.length > 0" class="karmic-section">
          <h3 class="section-title">🔄 业力课题</h3>
          <div v-for="kd in karmicDebts" :key="kd.number" class="karmic-card">
            <div class="karmic-header">
              <span class="karmic-icon">{{ kd.icon }}</span>
              <div class="karmic-title-group">
                <span class="karmic-number">{{ kd.number }}</span>
                <span class="karmic-theme">{{ kd.theme }}</span>
              </div>
            </div>
            <p class="karmic-challenge">{{ kd.challenge }}</p>
            <div class="karmic-growth">
              <span class="growth-label">🌿 成长路径</span>
              <p class="growth-text">{{ kd.growth_path }}</p>
            </div>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ kd.momo_tip }}</p>
            </div>
          </div>
        </div>

        <!-- Weakness Arrows -->
        <div v-if="weaknessArrows.length > 0" class="weakness-section">
          <h3 class="section-title">⚠️ 能量预警防线</h3>
          <div v-for="wa in weaknessArrows" :key="wa.id" class="weakness-card" :class="'severity-' + wa.severity">
            <div class="weakness-header">
              <span class="weakness-icon">{{ wa.icon }}</span>
              <span class="weakness-name">{{ wa.name }}</span>
              <span class="weakness-en">{{ wa.name_en }}</span>
            </div>
            <p class="weakness-condition">触发条件：{{ wa.condition }}</p>
            <p class="weakness-warning">{{ wa.warning }}</p>
            <div class="momo-tip-box">
              <span class="tip-icon">🛡️</span>
              <p class="tip-text">{{ wa.advice }}</p>
            </div>
          </div>
        </div>

        <!-- Pinnacles Timeline -->
        <div v-if="pinnacles.length > 0" class="pinnacles-section">
          <h3 class="section-title">⏳ 四大人生运势</h3>
          <div class="pinnacles-timeline">
            <div v-for="(p, idx) in pinnacles" :key="idx" 
                 class="pinnacle-item" :class="{ 'pinnacle-current': p.isCurrent }">
              <div class="pinnacle-marker">
                <div class="pinnacle-dot" :class="{ active: p.isCurrent }"></div>
                <div v-if="idx < pinnacles.length - 1" class="pinnacle-line"></div>
              </div>
              <div class="pinnacle-content">
                <div class="pinnacle-header">
                  <span class="pinnacle-label">{{ p.label }}</span>
                  <span class="pinnacle-keyword">{{ p.keyword }}</span>
                  <span v-if="p.isCurrent" class="pinnacle-badge">当前</span>
                </div>
                <div class="pinnacle-age">{{ p.startAge }}~{{ p.endAge === 99 ? '∞' : p.endAge }}岁（{{ p.startYear }}~{{ p.endYear }}年）</div>
                <div class="pinnacle-num-row">
                  <span class="pinnacle-num">{{ p.num }}号能量</span>
                  <span class="pinnacle-phase">{{ p.phase }}</span>
                </div>
                <p class="pinnacle-theme">{{ p.theme }}</p>
                <p class="pinnacle-energy">{{ p.energy }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Health Hints -->
        <div v-if="healthHints.length > 0" class="health-section">
          <h3 class="section-title">🏥 五行健康提示</h3>
          <div v-for="(h, idx) in healthHints" :key="idx" class="health-card">
            <div class="health-header">
              <span class="health-element">{{ h.element }}</span>
              <span class="health-organ">{{ h.organ }}</span>
              <span class="health-season">{{ h.season }}季易感</span>
            </div>
            <div class="health-risk">
              <span class="risk-label">⚡ 易感风险</span>
              <p class="risk-text">{{ h.risk }}</p>
            </div>
            <div class="momo-tip-box">
              <span class="tip-icon">💊</span>
              <p class="tip-text">{{ h.prevention }}</p>
            </div>
          </div>
        </div>

        <!-- Year Forecast with Slider -->
        <div class="year-forecast-section">
          <h3 class="section-title">🌟 流年运势</h3>
          <div class="flow-year-slider">
            <button class="slider-btn" @click="flowYearOffset = Math.max(flowYearOffset - 1, -5)">◀</button>
            <div class="slider-years">
              <span v-for="offset in [-2, -1, 0, 1, 2]" :key="offset"
                    class="slider-year-item" 
                    :class="{ active: flowYearOffset === offset }"
                    @click="flowYearOffset = offset">
                {{ new Date().getFullYear() + offset }}
              </span>
            </div>
            <button class="slider-btn" @click="flowYearOffset = Math.min(flowYearOffset + 1, 5)">▶</button>
          </div>
          <div v-if="selectedFlowYear" class="forecast-card">
            <div class="forecast-header">
              <span class="forecast-year-type">{{ selectedFlowYear.personalYear }}号年 · {{ selectedFlowYear.year }}</span>
              <span class="forecast-theme">{{ selectedFlowYear.theme }}</span>
            </div>
            <p class="forecast-summary">{{ selectedFlowYear.summary }}</p>
            <div class="forecast-actions">
              <div class="action-group">
                <h4 class="action-title">✅ 适合做的事</h4>
                <ul class="action-list">
                  <li v-for="(action, idx) in selectedFlowYear.action_todo" :key="idx">{{ action }}</li>
                </ul>
              </div>
              <div class="action-group">
                <h4 class="action-title">⛔ 不适合做的事</h4>
                <ul class="action-list avoid-list">
                  <li v-for="(action, idx) in selectedFlowYear.action_not_do" :key="idx">{{ action }}</li>
                </ul>
              </div>
            </div>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ selectedFlowYear.momo_tip }}</p>
            </div>
          </div>
        </div>

        <!-- Synastry Sub-module (temporarily disabled — keep code for future refactor) -->
        <div v-if="false" class="synastry-section">
          <h3 class="section-title">💞 人际结合码</h3>
          <div class="synastry-input-card">
            <p class="synastry-desc">输入对方的生日，解锁你们的能量互动密码</p>
            <div class="synastry-inputs">
              <input v-model="partnerYear" type="number" placeholder="YYYY" class="date-input date-input-year" />
              <input v-model="partnerMonth" type="number" placeholder="MM" class="date-input date-input-month" min="1" max="12" />
              <input v-model="partnerDay" type="number" placeholder="DD" class="date-input date-input-day" min="1" max="31" />
            </div>
            <button class="synastry-btn" :disabled="!partnerYear || !partnerMonth || !partnerDay || synastryCalculating" @click="handleSynastryCalc">
              <span v-if="synastryCalculating">计算中...</span>
              <span v-else>💫 解锁结合码</span>
            </button>
          </div>
          <div v-if="synastryResult" class="synastry-result-card">
            <div class="synastry-code-display">
              <span class="synastry-person">{{ synastryResult.person1 }}号</span>
              <span class="synastry-plus">+</span>
              <span class="synastry-person">{{ synastryResult.person2 }}号</span>
              <span class="synastry-equals">=</span>
              <span class="synastry-code" :class="{ master: synastryResult.isMaster11 }">{{ synastryResult.code }}</span>
            </div>
            <div class="synastry-dynamic">{{ synastryResult.dynamic }}</div>
            <div class="synastry-detail">
              <div class="synastry-block">
                <span class="block-label">💚 互补优势</span>
                <p>{{ synastryResult.strength }}</p>
              </div>
              <div class="synastry-block conflict">
                <span class="block-label">⚡ 冲突触发点</span>
                <p>{{ synastryResult.conflict }}</p>
              </div>
            </div>
            <div class="momo-tip-box">
              <span class="tip-icon">💡</span>
              <p class="tip-text">{{ synastryResult.advice }}</p>
            </div>
          </div>
        </div>

        <!-- AI Personalized Summary -->
        <div class="ai-summary-section">
          <h3 class="section-title">🐙 墨墨的总结</h3>
          <div class="ai-summary-card" :style="aiCardBorderStyle">
            <div v-if="isAiLoading && !aiSummary" class="ai-loading">
              <div class="ai-loading-dots">
                <span></span><span></span><span></span>
              </div>
              <p class="ai-loading-text">墨墨正在为你生成专属建议...</p>
            </div>
            <div v-else-if="aiError && !aiSummary" class="ai-error">
              <span class="ai-error-icon">😢</span>
              <p class="ai-error-text">{{ aiError }}</p>
              <button class="ai-retry-btn" @click="triggerAiSummary">重新生成</button>
            </div>
            <div v-else class="ai-content">
              <div class="ai-text">{{ aiSummary }}<span v-if="isAiLoading" class="ai-cursor">|</span></div>
              <div v-if="!isAiLoading && aiSummary" class="ai-footer">
                <span class="ai-powered">🐙 墨墨为你生成 · 仅供参考</span>
              </div>
            </div>
          </div>
        </div>

        <div class="spacer"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { generateNumerologySummary } from '../services/deepseekService'
import type { NumerologyData } from '../services/deepseekService'
import { useRouter } from 'vue-router'
import api from '../services/api'
import { useInkCoin } from '../composables/useInkCoin'
import InkCoinConfirmDialog from '../components/InkCoinConfirmDialog.vue'
import NineRadarChart from '../components/NineRadarChart.vue'

// Import JSON data
const nineNumbersData = {
  modules: {
    life_path_numbers: [] as any[],
    lo_shu_grid: [] as any[],
    arrows: [] as any[],
    personal_year_forecast: [] as any[],
    element_clusters: [] as any[],
    frequency_analysis: [] as any[],
    secondary_lines: [] as any[],
    emotional_warnings: null as any,
    special_patterns: [] as any[],
    karmic_debt_numbers: [] as any[],
    weakness_arrows: [] as any[],
    pinnacles_rules: null as any,
    pinnacle_meanings: [] as any[],
    health_mapping: [] as any[],
    synastry_codes: [] as any[]
  }
}

// Load JSON data
async function loadNineNumbersData() {
  try {
    const response = await fetch('/NineNumbers.json')
    const data = await response.json()
    Object.assign(nineNumbersData, data)
  } catch (error) {
    console.error('Failed to load NineNumbers.json:', error)
  }
}

const router = useRouter()

// 墨币系统
const { checkPrice, consumeCoins } = useInkCoin()
const showInkCoinDialog = ref(false)
const inkCoinPriceInfo = ref<any>(null)

// State
const year = ref('')
const month = ref('')
const day = ref('')
const lifePathNumber = ref<number | null>(null)
const displayNumber = ref(0)
const gridCounts = ref<Record<number, number>>({})
const insights = ref<any>(null)
const gridAnalysis = ref<any[]>([])
const activeArrows = ref<any[]>([])
const yearForecast = ref<any>(null)
const currentYear = ref(new Date().getFullYear())
const isLoading = ref(false)
const showResults = ref(false)
const flippedCells = ref<Record<number, boolean>>({})
const expandedLesson = ref<string | null>(null)
const elementInfo = ref<any>(null)
const frequencyData = ref<any[]>([])
const secondaryLinesActive = ref<any[]>([])
const emotionalWarnings = ref<any[]>([])
const specialPatterns = ref<any[]>([])
const zeroCount = ref(0)
const rawSum = ref(0)
const rawLifePath = ref(0)
const isMasterNumber = ref(false)

// Phase 1 new state: karmic debts, weakness arrows, pinnacles, health, synastry
const karmicDebts = ref<any[]>([])
const weaknessArrows = ref<any[]>([])
const pinnacles = ref<any[]>([])
const healthHints = ref<any[]>([])
// Synastry sub-module state
const showSynastry = ref(false)
const partnerYear = ref('')
const partnerMonth = ref('')
const partnerDay = ref('')
const synastryResult = ref<any>(null)
const synastryCalculating = ref(false)
// Flow year slider
const flowYearOffset = ref(0)

// AI Summary state
const aiSummary = ref('')
const isAiLoading = ref(false)
const aiError = ref('')
const loadingProgress = ref(0)

// Re-entry detection
const showReentryModal = ref(false)
const existingBadgeLabel = ref('')

// Personality color themes for numbers 1-9
const personalityThemes: Record<number, { primary: string; secondary: string; accent: string }> = {
  1: { primary: '#2E7D32', secondary: '#81C784', accent: '#C8E6C9' },  // 巨木星 深绿+浅绿
  2: { primary: '#43A047', secondary: '#A5D6A7', accent: '#E8F5E9' },  // 花朵星 绿色系
  3: { primary: '#D32F2F', secondary: '#EF5350', accent: '#FFCDD2' },  // 野火星 红色系
  4: { primary: '#E53935', secondary: '#EF9A9A', accent: '#FFEBEE' },  // 蜡烛星 粉红系
  5: { primary: '#F9A825', secondary: '#FFF176', accent: '#FFF9C4' },  // 飞土星 黄色系
  6: { primary: '#795548', secondary: '#BCAAA4', accent: '#EFEBE9' },  // 柔土星 棕色系
  7: { primary: '#FF8F00', secondary: '#FFD54F', accent: '#FFF8E1' },  // 生金星 金色系
  8: { primary: '#546E7A', secondary: '#CFD8DC', accent: '#ECEFF1' },  // 熟金星 银色系
  9: { primary: '#1565C0', secondary: '#64B5F6', accent: '#E3F2FD' },  // 智慧水星 蓝色系
}

// Computed: Soul Card dynamic gradient style
const soulCardStyle = computed(() => {
  const num = displayNumber.value
  const theme = personalityThemes[num] || personalityThemes[1]
  return {
    background: `linear-gradient(135deg, ${theme.primary} 0%, ${theme.secondary} 50%, ${theme.primary}dd 100%)`,
    backgroundSize: '200% 200%',
    animation: 'meshMove 10s ease infinite'
  }
})

// Computed: AI card border gradient
const aiCardBorderStyle = computed(() => {
  const num = displayNumber.value
  const theme = personalityThemes[num] || personalityThemes[1]
  return {
    borderImage: `linear-gradient(135deg, ${theme.primary}, ${theme.secondary}) 1`
  }
})

// Computed
const canUnlock = computed(() => {
  return year.value && month.value && day.value
})

// Methods
function goBack() {
  router.push('/dashboard')
}

// Calculate Life Path Number
function calculateLifePath(y: number, m: number, d: number): number {
  const sumDigits = (num: number): number => {
    return num.toString().split('').reduce((sum, digit) => sum + parseInt(digit), 0)
  }

  let total = sumDigits(y) + sumDigits(m) + sumDigits(d)
  
  while (total > 9 && total !== 11 && total !== 22 && total !== 33) {
    total = sumDigits(total)
  }
  
  // Store raw life path for master number display
  rawLifePath.value = total
  isMasterNumber.value = [11, 22, 33, 44].includes(total)
  
  return total
}

// Get Grid Counts (now also counts 0)
function getGridCounts(y: number, m: number, d: number): Record<number, number> {
  const dateStr = `${y}${m}${d}`
  const counts: Record<number, number> = {}
  
  for (let i = 0; i <= 9; i++) {
    counts[i] = 0
  }
  
  for (const char of dateStr) {
    const digit = parseInt(char)
    if (digit >= 0 && digit <= 9) {
      counts[digit]++
    }
  }
  
  return counts
}

// Get element color based on five-element clusters
function getElementColor(num: number): string {
  const colors: Record<number, string> = {
    1: '#4CAF50', 2: '#66BB6A',  // 木 green
    3: '#EF5350', 4: '#E57373',  // 火 red
    5: '#FFC107', 6: '#A1887F',  // 土 yellow/brown
    7: '#FFD700', 8: '#F5F5F5',  // 金 gold/white
    9: '#42A5F5',                 // 水 blue
  }
  return colors[num] || '#D1D9E6'
}

// Get element info for a life path number
function getElementForNumber(num: number) {
  if (!nineNumbersData.modules.element_clusters) return null
  return nineNumbersData.modules.element_clusters.find((e: any) => e.number === num) || null
}

// Get frequency analysis for a digit at a given count
function getFrequencyLevel(num: number, count: number) {
  if (!nineNumbersData.modules.frequency_analysis) return null
  const fa = nineNumbersData.modules.frequency_analysis.find((f: any) => f.number === num)
  if (!fa) return null
  const level = Math.min(count, 3).toString()
  return { name: fa.name, ...fa.levels[level] }
}

// Check secondary lines
function checkSecondaryLines(counts: Record<number, number>) {
  if (!nineNumbersData.modules.secondary_lines) return []
  const lines = nineNumbersData.modules.secondary_lines
  const active: any[] = []
  lines.forEach((line: any) => {
    const numbers = line.id.split('-').map((n: string) => parseInt(n))
    const hasAll = numbers.every((n: number) => counts[n] > 0)
    if (hasAll) {
      active.push({ ...line })
    }
  })
  return active
}

// Check emotional warnings
function checkEmotionalWarnings(counts: Record<number, number>) {
  const warnings: any[] = []
  const ew = nineNumbersData.modules.emotional_warnings
  if (!ew) return warnings
  // Depression check
  const missingCount = Object.keys(counts).filter(k => parseInt(k) >= 1 && parseInt(k) <= 9 && counts[parseInt(k)] === 0).length
  const hasDepression = missingCount >= 5 || counts[7] === 2
  if (hasDepression) {
    warnings.push({ type: 'depression', ...ew.depression })
  }
  // Mania check
  const hasMania = counts[3] === 0 || counts[1] >= 3 || [3,4,9].some(n => counts[n] === 2)
  if (hasMania) {
    warnings.push({ type: 'mania', ...ew.mania })
  }
  return warnings
}

// Check special patterns
function checkSpecialPatterns(counts: Record<number, number>, lp: number, sum: number) {
  const patterns: any[] = []
  const sp = nineNumbersData.modules.special_patterns
  if (!sp) return patterns
  // Stagecoach: corners 1,3,7,9 any activated
  if ([1,3,7,9].some(n => counts[n] > 0)) {
    patterns.push(sp.find((p: any) => p.id === 'stagecoach'))
  }
  // Scholar: among 1,3,5,9,0 - two with freq>=2 OR one with freq>=3
  const scholarNums = [1,3,5,9,0]
  const doubleCount = scholarNums.filter(n => counts[n] >= 2).length
  const tripleCount = scholarNums.filter(n => counts[n] >= 3).length
  if (doubleCount >= 2 || tripleCount >= 1) {
    patterns.push(sp.find((p: any) => p.id === 'scholar'))
  }
  // Nirvana: master numbers 11/22/33/44
  if ([11,22,33,44].includes(lp)) {
    patterns.push(sp.find((p: any) => p.id === 'nirvana'))
  }
  // Nirvana Complete: all 1-9 present or only 1 missing
  const missingCount = [1,2,3,4,5,6,7,8,9].filter(n => counts[n] === 0).length
  if (missingCount <= 1) {
    patterns.push(sp.find((p: any) => p.id === 'nirvana_complete'))
  }
  // Three Talents: raw sum = 40 or 48
  if (sum === 40 || sum === 48) {
    patterns.push(sp.find((p: any) => p.id === 'three_talents'))
  }
  return patterns.filter(Boolean)
}

// ===== Phase 1 New Functions =====

// Detect karmic debt numbers during life path reduction
function detectKarmicDebts(y: number, m: number, d: number): any[] {
  const kd = nineNumbersData.modules.karmic_debt_numbers
  if (!kd || kd.length === 0) return []

  const sumDigits = (num: number): number =>
    num.toString().split('').reduce((sum, digit) => sum + parseInt(digit), 0)

  // Check intermediate sums during reduction
  const intermediates: number[] = []
  let total = sumDigits(y) + sumDigits(m) + sumDigits(d)
  intermediates.push(total)
  while (total > 9 && total !== 11 && total !== 22 && total !== 33) {
    total = sumDigits(total)
    intermediates.push(total)
  }

  const karmicNums = [13, 14, 16, 19]
  const detected: any[] = []
  for (const num of karmicNums) {
    if (intermediates.includes(num)) {
      const entry = kd.find((k: any) => k.number === num)
      if (entry) detected.push({ ...entry })
    }
  }
  return detected
}

// Check weakness arrows (all numbers in the line are missing)
function checkWeaknessArrows(counts: Record<number, number>): any[] {
  const wa = nineNumbersData.modules.weakness_arrows
  if (!wa || wa.length === 0) return []

  const active: any[] = []
  wa.forEach((arrow: any) => {
    const numbers = arrow.id.split('-').map((n: string) => parseInt(n))
    const allMissing = numbers.every((n: number) => counts[n] === 0)
    if (allMissing) {
      active.push({ ...arrow })
    }
  })
  return active
}

// Calculate Four Pinnacles (大运)
function calculatePinnacles(y: number, m: number, d: number, lifePath: number): any[] {
  const rules = nineNumbersData.modules.pinnacles_rules
  const meanings = nineNumbersData.modules.pinnacle_meanings
  if (!rules || !meanings || meanings.length === 0) return []

  const reduce = (num: number): number => {
    while (num > 9 && num !== 11 && num !== 22) {
      num = num.toString().split('').reduce((s, c) => s + parseInt(c), 0)
    }
    return num
  }

  const monthR = reduce(m)
  const dayR = reduce(d)
  const yearR = reduce(y.toString().split('').reduce((s, c) => s + parseInt(c), 0))
  const baseLP = lifePath > 9 ? (lifePath === 11 ? 2 : lifePath === 22 ? 4 : lifePath === 33 ? 6 : 8) : lifePath

  const p1 = reduce(monthR + dayR)
  const p2 = reduce(dayR + yearR)
  const p3 = reduce(p1 + p2)
  const p4 = reduce(monthR + yearR)

  const firstEnd = 36 - baseLP
  const birthYear = y
  const currentYr = new Date().getFullYear()
  const currentAge = currentYr - birthYear

  const pinnacleList = [
    { num: p1, label: '第一大运', phase: '早年塑型期', startAge: 0, endAge: firstEnd },
    { num: p2, label: '第二大运', phase: '青壮年拓展期', startAge: firstEnd + 1, endAge: firstEnd + 9 },
    { num: p3, label: '第三大运', phase: '中年整合期', startAge: firstEnd + 10, endAge: firstEnd + 18 },
    { num: p4, label: '第四大运', phase: '晚年圆满期', startAge: firstEnd + 19, endAge: 99 }
  ]

  return pinnacleList.map(p => {
    const meaning = meanings.find((m: any) => m.number === p.num) || { theme: '未知', energy: '', keyword: '' }
    const isCurrent = currentAge >= p.startAge && currentAge <= p.endAge
    return {
      ...p,
      theme: meaning.theme,
      energy: meaning.energy,
      keyword: meaning.keyword,
      isCurrent,
      startYear: birthYear + p.startAge,
      endYear: p.endAge === 99 ? '∞' : birthYear + p.endAge
    }
  })
}

// Get health hints based on life path number
function getHealthHints(lifePath: number): any[] {
  const hm = nineNumbersData.modules.health_mapping
  if (!hm || hm.length === 0) return []
  const baseNum = lifePath > 9 ? (lifePath === 11 ? 2 : lifePath === 22 ? 4 : lifePath === 33 ? 6 : 8) : lifePath
  return hm.filter((h: any) => h.number === baseNum)
}

// Calculate synastry combined code
function calculateSynastryCode(lp1: number, lp2: number): any {
  const codes = nineNumbersData.modules.synastry_codes
  if (!codes || codes.length === 0) return null

  const base1 = lp1 > 9 ? (lp1 === 11 ? 2 : lp1 === 22 ? 4 : lp1 === 33 ? 6 : 8) : lp1
  const base2 = lp2 > 9 ? (lp2 === 11 ? 2 : lp2 === 22 ? 4 : lp2 === 33 ? 6 : 8) : lp2

  let combined = base1 + base2
  const isMaster11 = combined === 11
  while (combined > 9 && combined !== 11) {
    combined = combined.toString().split('').reduce((s, c) => s + parseInt(c), 0)
  }

  const codeData = codes.find((c: any) => c.code === combined)
  return codeData ? {
    ...codeData,
    person1: base1,
    person2: base2,
    rawSum: base1 + base2,
    isMaster11
  } : null
}

// Handle synastry calculation
function handleSynastryCalc() {
  if (!partnerYear.value || !partnerMonth.value || !partnerDay.value || !lifePathNumber.value) return
  synastryCalculating.value = true
  const py = parseInt(partnerYear.value)
  const pm = parseInt(partnerMonth.value)
  const pd = parseInt(partnerDay.value)
  const partnerLP = calculateLifePath(py, pm, pd)
  // Restore original rawLifePath after partner calc
  const savedRawLP = rawLifePath.value
  const savedIsMaster = isMasterNumber.value
  synastryResult.value = calculateSynastryCode(
    lifePathNumber.value > 9 ? lifePathNumber.value : lifePathNumber.value,
    partnerLP
  )
  if (synastryResult.value) {
    synastryResult.value.partnerLP = partnerLP
  }
  rawLifePath.value = savedRawLP
  isMasterNumber.value = savedIsMaster
  synastryCalculating.value = false
}

// Calculate personal year for a given offset
function calculatePersonalYearForOffset(offset: number): any {
  if (!lifePathNumber.value) return null
  const baseLP = lifePathNumber.value > 9
    ? (lifePathNumber.value === 11 ? 2 : lifePathNumber.value === 22 ? 4 : lifePathNumber.value === 33 ? 6 : 8)
    : lifePathNumber.value
  const targetYear = new Date().getFullYear() + offset
  const sumDigits = (num: number): number =>
    num.toString().split('').reduce((sum, digit) => sum + parseInt(digit), 0)
  let monthVal = parseInt(month.value) || 1
  let dayVal = parseInt(day.value) || 1
  let total = sumDigits(targetYear) + sumDigits(monthVal) + sumDigits(dayVal)
  while (total > 9) total = sumDigits(total)
  const forecast = nineNumbersData.modules.personal_year_forecast[total - 1]
  return forecast ? { ...forecast, year: targetYear, personalYear: total } : null
}

// Computed: selected flow year forecast
const selectedFlowYear = computed(() => calculatePersonalYearForOffset(flowYearOffset.value))

// Check if line should be drawn
function hasLine(n1: number, n2: number, n3: number): boolean {
  return gridCounts.value[n1] > 0 && gridCounts.value[n2] > 0 && gridCounts.value[n3] > 0
}

// Check if weakness line should be drawn (all numbers missing)
function hasWeakLine(n1: number, n2: number, n3: number): boolean {
  return gridCounts.value[n1] === 0 && gridCounts.value[n2] === 0 && gridCounts.value[n3] === 0
}

// Toggle lesson expansion
function toggleLesson(id: string) {
  expandedLesson.value = expandedLesson.value === id ? null : id
}

function toggleFlip(num: number) {
  flippedCells.value[num] = !flippedCells.value[num]
}

function getAnalysisForNumber(num: number) {
  return gridAnalysis.value.find((a: any) => a.number === num) || null
}

// Animate number
watch(lifePathNumber, (newVal) => {
  if (newVal === null) return
  
  // Map master numbers to base digit for display (only show 1-9)
  const baseNum = newVal > 9 
    ? (newVal === 11 ? 2 : newVal === 22 ? 4 : newVal === 33 ? 6 : newVal === 44 ? 8 : newVal) 
    : newVal
  
  let start = 0
  const duration = 800
  const intervalTime = 30
  const steps = duration / intervalTime
  const increment = baseNum / steps

  const timer = setInterval(() => {
    start += increment
    if (start >= baseNum) {
      displayNumber.value = baseNum
      clearInterval(timer)
    } else {
      displayNumber.value = Math.ceil(start)
    }
  }, intervalTime)
})

// Analyze grid counts using frequency_analysis data
function analyzeGrid(counts: Record<number, number>) {
  const analysis: any[] = []
  
  for (let i = 1; i <= 9; i++) {
    const count = counts[i]
    const freqLevel = getFrequencyLevel(i, count)
    
    let statusClass = ''
    let statusText = ''
    let description = ''
    let suggestion = ''
    let freqName = ''
    
    if (freqLevel) {
      freqName = freqLevel.name
      statusText = freqLevel.status
      description = freqLevel.desc
      suggestion = freqLevel.advice || ''
      if (count === 0) statusClass = 'status-missing'
      else if (count === 1) statusClass = 'status-balanced'
      else if (count === 2) statusClass = 'status-excess'
      else statusClass = 'status-overload'
    } else {
      // Fallback to lo_shu_grid data
      const loShuGrid = nineNumbersData.modules.lo_shu_grid || []
      const gridData = loShuGrid.find((g: any) => g.number === i)
      if (gridData) {
        freqName = gridData.name
        if (count === 0) {
          statusClass = 'status-missing'; statusText = '缺失'
          description = gridData.missing; suggestion = gridData.momo_suggestion
        } else if (count <= 2) {
          statusClass = 'status-balanced'; statusText = '平衡'
          description = gridData.balanced
        } else {
          statusClass = 'status-excess'; statusText = '过多'
          description = gridData.excess
        }
      }
    }
    
    analysis.push({
      number: i, name: freqName, count,
      statusClass, statusText, description, suggestion
    })
  }
  
  return analysis
}

// Check active arrows
function checkArrows(counts: Record<number, number>) {
  if (!nineNumbersData.modules.arrows || nineNumbersData.modules.arrows.length === 0) {
    console.warn('Arrows data not loaded')
    return []
  }
  
  const arrows = nineNumbersData.modules.arrows
  const active: any[] = []
  
  arrows.forEach((arrow: any) => {
    const numbers = arrow.id.split('-').map((n: string) => parseInt(n))
    const hasAll = numbers.every((n: number) => counts[n] > 0)
    
    if (hasAll) {
      active.push({
        id: arrow.id,
        name: arrow.name,
        talent: arrow.talent,
        advice: arrow.advice
      })
    }
  })
  
  return active
}

// Calculate personal year
function calculatePersonalYear(lp: number): number {
  const year = new Date().getFullYear()
  const sumDigits = (num: number): number => {
    return num.toString().split('').reduce((sum, digit) => sum + parseInt(digit), 0)
  }
  
  let yearSum = sumDigits(year)
  while (yearSum > 9) {
    yearSum = sumDigits(yearSum)
  }
  
  let total = yearSum + lp
  while (total > 9) {
    total = sumDigits(total)
  }
  
  return total
}

// Fetch insights from JSON data
async function fetchInsights(lp: number, counts: Record<number, number>, sum: number) {
  // Load data if not loaded
  if (nineNumbersData.modules.life_path_numbers.length === 0) {
    await loadNineNumbersData()
  }
  
  // Simulate API call
  await new Promise(resolve => setTimeout(resolve, 1000))
  
  // Use actual lp for lookup, reduce master numbers for data lookup
  const lookupNum = lp > 9 ? (lp === 11 ? 2 : lp === 22 ? 4 : lp === 33 ? 6 : lp === 44 ? 8 : lp) : lp
  const lifePathData = nineNumbersData.modules.life_path_numbers.find(
    item => item.number === lookupNum
  )
  
  // Set element info
  elementInfo.value = getElementForNumber(lookupNum)
  
  // Set zero count
  zeroCount.value = counts[0] || 0
  
  // Analyze grid with frequency analysis
  gridAnalysis.value = analyzeGrid(counts)
  
  // Build frequency data for display
  frequencyData.value = []
  for (let i = 1; i <= 9; i++) {
    const fl = getFrequencyLevel(i, counts[i])
    if (fl) frequencyData.value.push({ number: i, count: counts[i], ...fl })
  }
  
  // Check arrows (main lines)
  activeArrows.value = checkArrows(counts)
  
  // Check secondary lines
  secondaryLinesActive.value = checkSecondaryLines(counts)
  
  // Check emotional warnings
  emotionalWarnings.value = checkEmotionalWarnings(counts)
  
  // Check special patterns
  specialPatterns.value = checkSpecialPatterns(counts, lp, sum)
  
  // Phase 1: Karmic debt detection
  const y = parseInt(year.value), m = parseInt(month.value), d = parseInt(day.value)
  karmicDebts.value = detectKarmicDebts(y, m, d)
  
  // Phase 1: Weakness arrows (empty lines)
  weaknessArrows.value = checkWeaknessArrows(counts)
  
  // Phase 1: Pinnacles calculation
  pinnacles.value = calculatePinnacles(y, m, d, lp)
  
  // Phase 1: Health hints
  healthHints.value = getHealthHints(lp)
  
  // Get year forecast
  const personalYear = calculatePersonalYear(lookupNum)
  const yearData = nineNumbersData.modules.personal_year_forecast[personalYear - 1]
  yearForecast.value = yearData || {
    title: `${personalYear}号年`,
    theme: '探索',
    summary: '这是充满可能性的一年。',
    action_todo: ['保持积极', '勇于尝试', '相信自己'],
    action_not_do: ['过度焦虑', '自我怀疑', '放弃梦想'],
    momo_tip: '相信自己，你可以的！'
  }
  
  if (!lifePathData) {
    console.error('Life path data not found for:', lookupNum)
    return {
      coreTitle: `生命数字 ${lp}`,
      momoVoice: '让墨墨为你解读生命密码~',
      keywords: ['独特', '神秘', '探索'],
      personality: { highlight: '你拥有独特的个性和天赋。', shadow: '每个人都有需要成长的地方。' },
      careerGuide: { advice: '找到适合自己的职业道路。', bestRoles: '发挥你的优势。', momoTip: '相信自己的选择！' },
      loveInsight: { view: '爱情需要用心经营。', mode: '真诚相待，互相理解。', momoTip: '爱自己，也爱他人。' }
    }
  }
  
  return {
    coreTitle: lifePathData.core_fields.title,
    momoVoice: lifePathData.core_fields.momo_voice,
    keywords: lifePathData.core_fields.keywords.split('、').map((k: string) => k.split(' (')[0]),
    personality: {
      highlight: lifePathData.personality.highlight,
      shadow: lifePathData.personality.shadow
    },
    careerGuide: {
      advice: lifePathData.career_guide.advice,
      bestRoles: lifePathData.career_guide.best_roles,
      momoTip: lifePathData.career_guide.momo_tip
    },
    loveInsight: {
      view: lifePathData.love_insight.view,
      mode: lifePathData.love_insight.mode,
      momoTip: lifePathData.love_insight.momo_tip
    }
  }
}

async function handleUnlock() {
  if (!canUnlock.value) return

  // 检查墨币价格
  const priceInfo = await checkPrice('numerology_basic')
  
  if (!priceInfo) {
    alert('无法获取功能价格，请稍后重试')
    return
  }
  
  // 如果是免费功能，直接开始
  if (priceInfo.is_free) {
    startNumerologyAnalysis()
    return
  }
  
  // 显示墨币确认对话框
  inkCoinPriceInfo.value = priceInfo
  showInkCoinDialog.value = true
}

// 确认消费墨币后开始分析
async function handleInkCoinConfirm() {
  if (!inkCoinPriceInfo.value) return
  
  // 消费墨币
  const result = await consumeCoins('numerology_basic', {
    detail: `灵宫九数分析 - ${year.value}/${month.value}/${day.value}`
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
  
  // 消费成功，关闭对话框，开始分析
  showInkCoinDialog.value = false
  startNumerologyAnalysis()
}

// 取消消费
function handleInkCoinCancel() {
  showInkCoinDialog.value = false
  inkCoinPriceInfo.value = null
}

// 实际的九数分析逻辑
async function startNumerologyAnalysis() {
  isLoading.value = true
  loadingProgress.value = 0
  showResults.value = false
  
  // Start a slow progress animation (0-70% over ~4 seconds while data loads)
  let progressTimer: ReturnType<typeof setInterval> | null = null
  progressTimer = setInterval(() => {
    if (loadingProgress.value < 70) {
      loadingProgress.value += 0.875 // ~70% over 4 seconds at 50ms intervals
    }
  }, 50)
  
  try {
    const y = parseInt(year.value)
    const m = parseInt(month.value)
    const d = parseInt(day.value)
    
    // Calculate raw sum for special pattern detection
    const dateStr = `${y}${m}${d}`
    const rSum = dateStr.split('').reduce((s, c) => s + parseInt(c), 0)
    rawSum.value = rSum
    
    // Calculate
    lifePathNumber.value = calculateLifePath(y, m, d)
    localStorage.setItem('soul_badge_ninenumbers', lifePathNumber.value.toString())
    
    gridCounts.value = getGridCounts(y, m, d)
    
    // Fetch insights
    insights.value = await fetchInsights(lifePathNumber.value, gridCounts.value, rSum)
    
    // Data loaded, speed up progress to 85%
    if (progressTimer) clearInterval(progressTimer)
    loadingProgress.value = 75
    progressTimer = setInterval(() => {
      if (loadingProgress.value < 95) {
        loadingProgress.value += 0.2
      }
    }, 50)
    
    // Trigger AI summary and WAIT for it to complete
    await triggerAiSummary()
    
    // AI complete — finish progress bar
    if (progressTimer) clearInterval(progressTimer)
    loadingProgress.value = 100
    
    // Brief pause to show 100%
    await new Promise(resolve => setTimeout(resolve, 500))
    
    isLoading.value = false
    showResults.value = true
    
    // Scroll to top of results
    setTimeout(() => {
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }, 100)
  } catch (error) {
    console.error('Failed to fetch insights:', error)
    if (progressTimer) clearInterval(progressTimer)
    isLoading.value = false
    alert('加载数据失败，请刷新页面重试')
  }
}

// AI Summary generation
async function triggerAiSummary() {
  if (!insights.value || !lifePathNumber.value) return
  
  const lookupNum = lifePathNumber.value > 9 
    ? (lifePathNumber.value === 11 ? 2 : lifePathNumber.value === 22 ? 4 : lifePathNumber.value === 33 ? 6 : lifePathNumber.value === 44 ? 8 : lifePathNumber.value) 
    : lifePathNumber.value
  
  aiSummary.value = ''
  aiError.value = ''
  isAiLoading.value = true
  
  // Build grid analysis summary
  const gridSummaryParts: string[] = []
  gridAnalysis.value.forEach((a: any) => {
    if (a.count === 0) {
      gridSummaryParts.push(`数字${a.number}缺失(${a.name})`)
    } else if (a.count >= 3) {
      gridSummaryParts.push(`数字${a.number}过载×${a.count}(${a.name})`)
    } else if (a.count === 2) {
      gridSummaryParts.push(`数字${a.number}叠加×${a.count}(${a.name})`)
    }
  })
  
  // Build pinnacle info string
  const currentPinnacle = pinnacles.value.find((p: any) => p.isCurrent)
  const pinnacleInfoStr = currentPinnacle
    ? `当前处于${currentPinnacle.label}（${currentPinnacle.phase}），${currentPinnacle.startAge}~${currentPinnacle.endAge === 99 ? '∞' : currentPinnacle.endAge}岁，${currentPinnacle.num}号能量「${currentPinnacle.theme}」：${currentPinnacle.energy}`
    : ''

  // Build health hints string
  const healthStr = healthHints.value.map((h: any) =>
    `${h.element}行（${h.organ}）：${h.risk}，建议：${h.prevention}`
  ).join('；')

  const data: NumerologyData = {
    life_path_number: lookupNum,
    is_master_number: isMasterNumber.value,
    master_number: isMasterNumber.value ? rawLifePath.value : null,
    core_title: insights.value.coreTitle || '',
    personality_highlight: insights.value.personality?.highlight || '',
    personality_shadow: insights.value.personality?.shadow || '',
    career_advice: insights.value.careerGuide?.advice || '',
    love_insight: insights.value.loveInsight?.view || '',
    element_info: elementInfo.value ? {
      element: elementInfo.value.element || '',
      star_name: elementInfo.value.star_name || '',
      disc: elementInfo.value.disc || ''
    } : null,
    active_arrows: activeArrows.value.map((a: any) => a.name),
    emotional_warnings: emotionalWarnings.value.map((w: any) => w.name),
    grid_analysis_summary: gridSummaryParts.join('；') || '各数字能量较为平衡',
    // Phase 2: new data fields
    pinnacle_info: pinnacleInfoStr || undefined,
    karmic_debts: karmicDebts.value.length > 0
      ? karmicDebts.value.map((k: any) => `${k.number}号业力「${k.theme}」：${k.challenge}`)
      : undefined,
    weakness_arrows: weaknessArrows.value.length > 0
      ? weaknessArrows.value.map((w: any) => `${w.name}（${w.condition}）`)
      : undefined,
    health_hints: healthStr || undefined
  }
  
  await generateNumerologySummary(
    data,
    (chunk: string) => {
      aiSummary.value += chunk
    },
    () => {
      isAiLoading.value = false
      // Save soul report (fire-and-forget)
      api.metaphysics.saveSoulReport('nine_numbers', {
        report_data: {
          life_path_number: lifePathNumber.value,
          core_title: insights.value?.coreTitle || '',
          element: elementInfo.value?.element || ''
        },
        ai_summary: aiSummary.value.slice(0, 5000),
        badge_label: lifePathNumber.value?.toString() || ''
      }).then(() => {
        console.log('[NineNumbers] Soul report saved successfully')
      }).catch((err: any) => {
        console.warn('[NineNumbers] Failed to save soul report:', err)
      })
    },
    (error: string) => {
      aiError.value = error
      isAiLoading.value = false
    }
  )
}

// Re-entry detection on mount
onMounted(async () => {
  try {
    const checkRes = await api.metaphysics.checkSoulReport('nine_numbers')
    if (checkRes.ok && (checkRes.data as any)?.exists) {
      existingBadgeLabel.value = (checkRes.data as any).badge_label || ''
      showReentryModal.value = true
    }
  } catch (err) {
    console.log('[NineNumbers] Re-entry check failed:', err)
  }
})
</script>

<style scoped>
/* Import Fonts */
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&family=ZCOOL+KuaiLe&display=swap');

/* Root Variables */
:root {
  --canvas: #F9FAFB;
  --surface: #FFFFFF;
  --ink: #2D3436;
  --secondary: #636E72;
  --accent-fire: #FFB7B2;
  --accent-light: #FFE29F;
  --accent-earth: #C7CEEA;
  --accent-water: #A0E4CB;
}

.nine-numbers-container {
  min-height: 100vh;
  background-color: var(--canvas);
  color: var(--ink);
  position: relative;
  overflow-y: auto;
  font-family: 'Nunito', sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* Hide scrollbar */
.nine-numbers-container::-webkit-scrollbar {
  display: none;
}

.nine-numbers-container {
  -ms-overflow-style: none;
  scrollbar-width: none;
}

.back-btn {
  position: fixed;
  top: 1.5rem;
  left: 1.5rem;
  z-index: 100;
  background: var(--surface);
  border: 2px solid rgba(255, 255, 255, 0.8);
  border-radius: 50%;
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
}

.back-btn:hover {
  transform: scale(1.05);
}

.back-btn:active {
  box-shadow: inset 6px 6px 10px #D1D9E6, inset -6px -6px 10px #FFFFFF;
}

.back-btn svg {
  width: 24px;
  height: 24px;
  color: var(--secondary);
}

.content-wrapper {
  max-width: 480px;
  width: 100%;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
}

/* Mascot Header */
.mascot-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2.5rem 1.5rem 1.5rem;
  position: relative;
}

.bubble {
  margin-bottom: 1rem;
  padding: 0.5rem 1rem;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(8px);
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  animation: float 3s ease-in-out infinite;
}

.bubble-text {
  color: var(--secondary);
  font-size: 0.875rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.mascot-circle {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent-earth), var(--accent-water));
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 2rem;
  animation: float 3s ease-in-out infinite;
  animation-delay: 0.2s;
}

.mascot-emoji {
  font-size: 3rem;
}

.mascot-img {
  width: 80%;
  height: 80%;
  object-fit: contain;
  filter: drop-shadow(0 4px 8px rgba(50, 30, 10, 0.15));
}

/* Loading Animation Phase */
.loading-phase {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 200;
  background: var(--bg);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.loading-blobs {
  position: absolute;
  width: 300px;
  height: 300px;
  pointer-events: none;
}

.blob {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  mix-blend-mode: multiply;
  filter: blur(40px);
  opacity: 0.7;
  animation: blobMorph 8s ease-in-out infinite, blobSpin 20s linear infinite;
}

.blob-gold {
  background: linear-gradient(to bottom right, #F9D4A1, #F8E6C9);
}

.blob-pink {
  left: 40px;
  background: #FFC8B3;
  animation-delay: -2s;
  animation-direction: reverse;
}

.blob-purple {
  top: -40px;
  left: 20px;
  background: #DBCDF0;
  animation-delay: -4s;
}

@keyframes blobMorph {
  0%, 100% { border-radius: 60% 40% 30% 70% / 60% 30% 70% 40%; }
  50% { border-radius: 30% 60% 70% 40% / 50% 60% 30% 60%; }
}

@keyframes blobSpin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.loading-glass-card {
  position: relative;
  z-index: 10;
  width: 280px;
  height: 320px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(24px);
  -webkit-backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.4);
  box-shadow: 0 24px 48px rgba(0, 0, 0, 0.04);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: loadingFloat 4s ease-in-out infinite;
}

@keyframes loadingFloat {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

.loading-card-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1.5rem;
  padding: 2rem;
}

.loading-star {
  color: #F9D4A1;
  animation: pulseStar 1.5s ease-in-out infinite;
}

@keyframes pulseStar {
  0%, 100% { transform: scale(1); opacity: 0.6; }
  50% { transform: scale(1.15); opacity: 1; }
}

.loading-sense-text {
  font-size: 0.875rem;
  letter-spacing: 0.15em;
  color: var(--secondary);
  font-family: 'ZCOOL KuaiLe', cursive;
  margin: 0;
}

.typing-dots::after {
  content: '';
  animation: typingDot 2s infinite steps(1);
}

@keyframes typingDot {
  0% { content: ''; }
  25% { content: '.'; }
  50% { content: '..'; }
  75% { content: '...'; }
  100% { content: ''; }
}

.loading-progress-bar {
  width: 100%;
  height: 4px;
  background: rgba(200, 200, 200, 0.2);
  overflow: hidden;
}

.loading-progress-fill {
  height: 100%;
  background: linear-gradient(to right, #F9D4A1, #FFC8B3, #DBCDF0);
  transition: width 0.1s linear;
  border-radius: 0 2px 2px 0;
}

.date-input-container {
  display: flex;
  gap: 0.75rem;
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  justify-content: center;
}

.date-input {
  height: 56px;
  background: #F0F2F5;
  border-radius: 16px;
  text-align: center;
  color: var(--ink);
  font-size: 1.125rem;
  font-weight: bold;
  font-family: 'Nunito', sans-serif;
  box-shadow: inset 6px 6px 10px #D1D9E6, inset -6px -6px 10px #FFFFFF;
  border: none;
  outline: none;
  transition: all 0.3s;
}

.date-input::placeholder {
  color: #B2BCC7;
}

.date-input:focus {
  box-shadow: inset 6px 6px 10px #D1D9E6, inset -6px -6px 10px #FFFFFF, 0 0 0 2px rgba(255, 226, 159, 0.5);
}

.date-input-year {
  width: 45%;
}

.date-input-month,
.date-input-day {
  width: 25%;
}

.unlock-btn {
  width: calc(100% - 3rem);
  height: 56px;
  border-radius: 9999px;
  background: linear-gradient(135deg, #FF9A9E, #FECFEF);
  color: white;
  font-size: 1.25rem;
  font-family: 'ZCOOL KuaiLe', cursive;
  letter-spacing: 0.05em;
  border: none;
  cursor: pointer;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.unlock-btn:hover:not(:disabled) {
  transform: scale(1.02);
}

.unlock-btn:active:not(:disabled) {
  transform: scale(0.98);
  box-shadow: inset 6px 6px 10px rgba(209, 217, 230, 0.5), inset -6px -6px 10px rgba(255, 255, 255, 0.5);
}

.unlock-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading-spinner {
  width: 24px;
  height: 24px;
  border: 3px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

/* Results Section */
.results-section {
  display: flex;
  flex-direction: column;
  width: 100%;
}

/* Soul Card */
.soul-card {
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  width: 100%;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.1s;
  opacity: 0;
}

.soul-card-inner {
  border-radius: 24px;
  padding: 2.5rem 1.5rem 4rem;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 280px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  transition: background 0.6s ease;
}

@keyframes meshMove {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.glass-reflection {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 50%;
  background: linear-gradient(to bottom, rgba(255, 255, 255, 0.2), transparent);
  pointer-events: none;
}

/* Master Number Badge */
.master-badge {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  margin-top: 0.5rem;
  padding: 0.2rem 0.75rem;
  background: rgba(255, 215, 0, 0.25);
  backdrop-filter: blur(8px);
  border-radius: 9999px;
  border: 1px solid rgba(255, 215, 0, 0.4);
  animation: float 3s ease-in-out infinite;
}

.master-badge-icon {
  font-size: 0.75rem;
}

.master-badge-text {
  font-size: 0.7rem;
  font-weight: 700;
  color: rgba(255, 255, 255, 0.95);
  letter-spacing: 0.05em;
}

.soul-content {
  position: relative;
  z-index: 10;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: white;
}

.soul-number {
  font-size: 5rem;
  font-weight: bold;
  line-height: 1;
  letter-spacing: -0.05em;
  font-family: 'Nunito', sans-serif;
  text-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.soul-title-badge {
  margin-top: 0.5rem;
  padding: 0.25rem 1rem;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(12px);
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.soul-title-text {
  font-size: 0.875rem;
  font-family: 'ZCOOL KuaiLe', cursive;
  letter-spacing: 0.1em;
}

.soul-decorations {
  position: absolute;
  bottom: 1rem;
  display: flex;
  gap: 0.5rem;
  z-index: 5;
}

.soul-deco-item {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

/* Energy Grid */
.energy-grid-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.2s;
  opacity: 0;
}

.section-title {
  color: var(--ink);
  font-family: 'ZCOOL KuaiLe', cursive;
  font-size: 1.125rem;
  margin-bottom: 1rem;
  margin-left: 0.25rem;
}

.energy-grid-wrapper {
  position: relative;
  padding: 0.5rem;
}

.connection-lines {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 10;
  mix-blend-mode: multiply;
}

.energy-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

/* Flip Card Wrapper */
.grid-cell-wrapper {
  aspect-ratio: 1;
  perspective: 600px;
  cursor: pointer;
}

.grid-cell-inner {
  position: relative;
  width: 100%;
  height: 100%;
  transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
  transform-style: preserve-3d;
}

.grid-cell-wrapper.flipped .grid-cell-inner {
  transform: rotateY(180deg);
}

.grid-cell {
  position: absolute;
  width: 100%;
  height: 100%;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}

/* Front Face */
.grid-cell-front {
  background: #F0F2F5;
  box-shadow: inset 6px 6px 10px #D1D9E6, inset -6px -6px 10px #FFFFFF;
  z-index: 2;
}

.grid-cell-front.active {
  background: var(--surface);
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.8);
}

.grid-cell-wrapper:active .grid-cell-front {
  transform: scale(0.95);
}

.grid-number {
  font-size: 1.5rem;
  font-weight: bold;
  font-family: 'Nunito', sans-serif;
  color: #B2BCC7;
}

.grid-cell-front.active .grid-number {
  color: var(--ink);
}

.flip-hint {
  position: absolute;
  bottom: 0.5rem;
  font-size: 0.625rem;
  color: #B2BCC7;
  opacity: 0;
  transition: opacity 0.3s;
}

.grid-cell-wrapper:hover .flip-hint {
  opacity: 1;
}

.grid-dots {
  position: absolute;
  top: 0.5rem;
  right: 0.5rem;
  display: flex;
  gap: 0.25rem;
}

.grid-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.grid-dot-extra {
  background-color: var(--secondary);
  opacity: 0.5;
}

/* Back Face */
.grid-cell-back {
  transform: rotateY(180deg);
  background: var(--surface);
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid rgba(255, 255, 255, 0.8);
  padding: 0.5rem;
  overflow-y: auto;
  justify-content: flex-start;
  align-items: stretch;
  gap: 0.25rem;
}

.grid-cell-back::-webkit-scrollbar {
  display: none;
}

.back-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  margin-bottom: 0.25rem;
}

.back-name {
  font-size: 0.6875rem;
  font-weight: 700;
  color: var(--ink);
  font-family: 'ZCOOL KuaiLe', cursive;
}

.back-status {
  padding: 0.125rem 0.375rem;
  border-radius: 9999px;
  font-size: 0.5625rem;
  font-weight: 600;
  flex-shrink: 0;
}

.back-desc {
  color: var(--secondary);
  font-size: 0.5625rem;
  line-height: 1.4;
  margin: 0;
  text-align: left;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 4;
  -webkit-box-orient: vertical;
}

.back-suggestion {
  display: flex;
  align-items: flex-start;
  gap: 0.25rem;
  background: rgba(255, 226, 159, 0.15);
  border-radius: 6px;
  padding: 0.25rem;
  font-size: 0.5rem;
  color: var(--ink);
  line-height: 1.3;
  margin-top: auto;
}

/* Momo Voice Section */
.momo-voice-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.15s;
  opacity: 0;
}

.momo-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent-earth), var(--accent-water));
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  flex-shrink: 0;
}

.momo-bubble {
  flex: 1;
  background: var(--surface);
  border-radius: 16px;
  padding: 1rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
  position: relative;
}

.momo-bubble::before {
  content: '';
  position: absolute;
  left: -8px;
  top: 16px;
  width: 0;
  height: 0;
  border-top: 8px solid transparent;
  border-bottom: 8px solid transparent;
  border-right: 8px solid var(--surface);
}

.momo-text {
  color: var(--secondary);
  font-size: 0.875rem;
  line-height: 1.5;
  font-family: 'ZCOOL KuaiLe', cursive;
  margin: 0;
}

/* Keywords Section */
.keywords-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.2s;
  opacity: 0;
}

.keyword-tag {
  padding: 0.5rem 1rem;
  background: var(--surface);
  border-radius: 9999px;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
  color: var(--ink);
  font-size: 0.875rem;
  font-weight: 600;
}

/* Content Cards */
.content-card {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 1.5rem;
  animation: fadeInUp 0.6s ease-out forwards;
  opacity: 0;
}

.content-card:nth-child(4) { animation-delay: 0.25s; }
.content-card:nth-child(5) { animation-delay: 0.3s; }
.content-card:nth-child(6) { animation-delay: 0.35s; }
.content-card:nth-child(7) { animation-delay: 0.4s; }

.card-title {
  color: var(--ink);
  font-family: 'ZCOOL KuaiLe', cursive;
  font-size: 1.125rem;
  margin: 0 0 1rem 0.25rem;
}

.card-text {
  background: var(--surface);
  border-radius: 16px;
  padding: 1.25rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
  color: var(--ink);
  font-size: 0.875rem;
  line-height: 1.7;
  margin: 0;
}

.shadow-card .card-text {
  background: linear-gradient(135deg, rgba(255, 183, 178, 0.1), rgba(199, 206, 234, 0.1));
}

.career-card .card-text,
.love-card .card-text {
  margin-bottom: 1rem;
}

.career-roles,
.love-mode {
  background: var(--surface);
  border-radius: 16px;
  padding: 1rem;
  box-shadow: inset 6px 6px 10px #D1D9E6, inset -6px -6px 10px #FFFFFF;
  margin-bottom: 1rem;
}

.roles-label,
.mode-label {
  font-size: 0.75rem;
  color: var(--secondary);
  font-weight: bold;
  display: block;
  margin-bottom: 0.5rem;
}

.roles-text,
.mode-text {
  color: var(--ink);
  font-size: 0.875rem;
  line-height: 1.6;
  margin: 0;
}

.momo-tip-box {
  background: linear-gradient(135deg, rgba(255, 226, 159, 0.2), rgba(255, 183, 178, 0.2));
  border-radius: 12px;
  padding: 0.75rem 1rem;
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  border: 1px solid rgba(255, 226, 159, 0.3);
}

.tip-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
}

.tip-text {
  color: var(--ink);
  font-size: 0.8125rem;
  line-height: 1.6;
  margin: 0;
  font-style: italic;
}

/* Grid Description */
.grid-description {
  color: var(--secondary);
  font-size: 0.875rem;
  margin: 0 0 1rem 0.25rem;
  line-height: 1.5;
}

/* Grid Analysis */
.grid-analysis {
  margin-top: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.analysis-card {
  background: var(--surface);
  border-radius: 16px;
  padding: 1rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
}

.analysis-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.analysis-number {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent-light), var(--accent-fire));
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  color: white;
  font-size: 0.875rem;
  flex-shrink: 0;
}

.analysis-name {
  flex: 1;
  color: var(--ink);
  font-weight: 600;
  font-size: 0.875rem;
}

.analysis-status {
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
}

.status-balanced {
  background: rgba(160, 228, 203, 0.3);
  color: #2D7A5F;
}

.status-missing {
  background: rgba(255, 183, 178, 0.3);
  color: #C7493A;
}

.status-excess {
  background: rgba(255, 226, 159, 0.3);
  color: #B8860B;
}

.analysis-text {
  color: var(--secondary);
  font-size: 0.8125rem;
  line-height: 1.6;
  margin: 0 0 0.75rem 0;
}

.analysis-suggestion {
  background: rgba(255, 226, 159, 0.15);
  border-radius: 8px;
  padding: 0.5rem 0.75rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  border: 1px solid rgba(255, 226, 159, 0.3);
}

.suggestion-icon {
  font-size: 1rem;
  flex-shrink: 0;
}

.suggestion-text {
  color: var(--ink);
  font-size: 0.75rem;
  line-height: 1.5;
}

/* Arrows Section */
.arrows-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.45s;
  opacity: 0;
}

.arrow-card {
  background: var(--surface);
  border-radius: 20px;
  padding: 1.25rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
  margin-bottom: 1rem;
}

.arrow-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.arrow-icon {
  font-size: 1.5rem;
}

.arrow-name {
  color: var(--ink);
  font-weight: bold;
  font-size: 1rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.arrow-talent {
  color: var(--secondary);
  font-size: 0.875rem;
  line-height: 1.7;
  margin: 0 0 1rem 0;
}

/* Year Forecast Section */
.year-forecast-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.5s;
  opacity: 0;
}

.forecast-card {
  background: var(--surface);
  border-radius: 20px;
  padding: 1.5rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
}

.forecast-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #F0F2F5;
}

.forecast-year-type {
  color: var(--ink);
  font-weight: bold;
  font-size: 1.125rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.forecast-theme {
  color: var(--secondary);
  font-size: 0.875rem;
  padding: 0.25rem 0.75rem;
  background: rgba(199, 206, 234, 0.2);
  border-radius: 9999px;
}

.forecast-summary {
  color: var(--ink);
  font-size: 0.875rem;
  line-height: 1.7;
  margin: 0 0 1.5rem 0;
}

.forecast-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 1rem;
}

.action-group {
  background: #F0F2F5;
  border-radius: 12px;
  padding: 1rem;
  box-shadow: inset 4px 4px 8px #D1D9E6, inset -4px -4px 8px #FFFFFF;
}

.action-title {
  color: var(--ink);
  font-size: 0.8125rem;
  font-weight: bold;
  margin: 0 0 0.75rem 0;
}

.action-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.action-list li {
  color: var(--secondary);
  font-size: 0.75rem;
  line-height: 1.6;
  padding-left: 1.25rem;
  position: relative;
  margin-bottom: 0.5rem;
}

.action-list li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: #2D7A5F;
  font-weight: bold;
}

.avoid-list li::before {
  content: '✗';
  color: #C7493A;
}

.action-list li:last-child {
  margin-bottom: 0;
}

.spacer {
  height: 4rem;
}

/* AI Summary Section */
.ai-summary-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.4s;
  opacity: 0;
}

.ai-summary-card {
  background: var(--surface);
  border-radius: 20px;
  padding: 1.5rem;
  border: 2px solid transparent;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  position: relative;
  overflow: hidden;
}

.ai-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 2rem 0;
  gap: 1rem;
}

.ai-loading-dots {
  display: flex;
  gap: 0.5rem;
}

.ai-loading-dots span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--secondary);
  animation: aiDotBounce 1.4s ease-in-out infinite both;
}

.ai-loading-dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.ai-loading-dots span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes aiDotBounce {
  0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
  40% { transform: scale(1); opacity: 1; }
}

.ai-loading-text {
  color: var(--secondary);
  font-size: 0.875rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.ai-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1.5rem 0;
  gap: 0.75rem;
}

.ai-error-icon {
  font-size: 2rem;
}

.ai-error-text {
  color: var(--secondary);
  font-size: 0.875rem;
  text-align: center;
}

.ai-retry-btn {
  padding: 0.5rem 1.25rem;
  border-radius: 9999px;
  border: 1px solid #D1D9E6;
  background: var(--surface);
  color: var(--ink);
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 4px 4px 8px #D1D9E6, -4px -4px 8px #FFFFFF;
}

.ai-retry-btn:hover {
  transform: scale(1.05);
}

.ai-retry-btn:active {
  box-shadow: inset 4px 4px 8px #D1D9E6, inset -4px -4px 8px #FFFFFF;
}

.ai-content {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.ai-text {
  color: var(--ink);
  font-size: 0.9375rem;
  line-height: 1.8;
  white-space: pre-wrap;
  word-break: break-word;
}

.ai-cursor {
  display: inline-block;
  color: var(--secondary);
  font-weight: bold;
  animation: aiCursorBlink 0.8s ease-in-out infinite;
}

@keyframes aiCursorBlink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.ai-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 0.75rem;
  border-top: 1px solid #F0F2F5;
}

.ai-powered {
  font-size: 0.75rem;
  color: var(--secondary);
  opacity: 0.7;
}

.ai-regenerate-btn {
  padding: 0.35rem 0.75rem;
  border-radius: 9999px;
  border: 1px solid #E0E0E0;
  background: transparent;
  color: var(--secondary);
  font-size: 0.75rem;
  cursor: pointer;
  transition: all 0.3s;
}

.ai-regenerate-btn:hover {
  background: #F5F5F5;
  color: var(--ink);
}

/* Dynamic Personality Colors */
.personality-color-1 { background: linear-gradient(135deg, #FF9A9E, #FECFEF); }
.personality-color-2 { background: linear-gradient(135deg, #A1C4FD, #C2E9FB); }
.personality-color-3 { background: linear-gradient(135deg, #84FAB0, #8FD3F4); }
.personality-color-4 { background: linear-gradient(135deg, #FBC2EB, #A6C1EE); }
.personality-color-5 { background: linear-gradient(135deg, #FFD3A5, #FD6585); }
.personality-color-6 { background: linear-gradient(135deg, #A8EDEA, #FEE3BC); }
.personality-color-7 { background: linear-gradient(135deg, #E0C3FC, #8EC5FC); }
.personality-color-8 { background: linear-gradient(135deg, #F093FB, #F5576C); }
.personality-color-9 { background: linear-gradient(135deg, #C3E4ED, #A6C1EE); }
.personality-color-11 { background: linear-gradient(135deg, #FFD700, #FFA500); } /* Master 11 */
.personality-color-22 { background: linear-gradient(135deg, #4CAF50, #8BC34A); } /* Master 22 */
.personality-color-33 { background: linear-gradient(135deg, #FF5722, #FFC107); } /* Master 33 */

/* AI Summary Card Borders */
.ai-border-1 { border-color: #FF9A9E; }
.ai-border-2 { border-color: #A1C4FD; }
.ai-border-3 { border-color: #84FAB0; }
.ai-border-4 { border-color: #FBC2EB; }
.ai-border-5 { border-color: #FFD3A5; }
.ai-border-6 { border-color: #A8EDEA; }
.ai-border-7 { border-color: #E0C3FC; }
.ai-border-8 { border-color: #F093FB; }
.ai-border-9 { border-color: #C3E4ED; }
.ai-border-11 { border-color: #FFD700; }
.ai-border-22 { border-color: #4CAF50; }
.ai-border-33 { border-color: #FF5722; }

@keyframes fadeInUp {
  0% {
    opacity: 0;
    transform: translateY(20px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

/* Element Badge */
.element-badge {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.75rem;
  padding: 0.25rem 0.75rem;
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(12px);
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.element-icon {
  font-size: 0.875rem;
  font-weight: 800;
}

.element-star {
  font-size: 0.75rem;
  color: rgba(255, 255, 255, 0.9);
  font-family: 'ZCOOL KuaiLe', cursive;
}

.element-disc {
  font-size: 0.625rem;
  padding: 0.125rem 0.375rem;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 6px;
  color: rgba(255, 255, 255, 0.8);
}

/* Status Overload */
.status-overload {
  background: rgba(244, 67, 54, 0.2);
  color: #C62828;
}

/* Secondary Line Card */
.secondary-line-card {
  background: linear-gradient(135deg, rgba(156, 39, 176, 0.05), rgba(233, 30, 99, 0.05)) !important;
  border: 1px solid rgba(156, 39, 176, 0.15) !important;
}

.secondary-badge {
  padding: 0.125rem 0.5rem;
  background: rgba(156, 39, 176, 0.12);
  color: #9C27B0;
  border-radius: 9999px;
  font-size: 0.6875rem;
  font-weight: 600;
  margin-left: auto;
}

/* Special Patterns Section */
.special-patterns-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.5s;
  opacity: 0;
}

.pattern-card {
  background: var(--surface);
  border-radius: 20px;
  padding: 1.25rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid rgba(255, 215, 0, 0.3);
  margin-bottom: 1rem;
  position: relative;
  overflow: hidden;
}

.pattern-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #FFD700, #FF9800, #FFD700);
}

.pattern-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.pattern-icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.pattern-title-group {
  display: flex;
  flex-direction: column;
  flex: 1;
}

.pattern-name {
  color: var(--ink);
  font-weight: bold;
  font-size: 1rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.pattern-subtitle {
  color: var(--secondary);
  font-size: 0.75rem;
}

.pattern-rarity {
  padding: 0.125rem 0.5rem;
  background: linear-gradient(135deg, rgba(255, 215, 0, 0.2), rgba(255, 152, 0, 0.2));
  color: #E65100;
  border-radius: 9999px;
  font-size: 0.6875rem;
  font-weight: 600;
  flex-shrink: 0;
}

.pattern-desc {
  color: var(--secondary);
  font-size: 0.875rem;
  line-height: 1.7;
  margin: 0 0 1rem 0;
}

/* Warnings Section */
.warnings-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.55s;
  opacity: 0;
}

.warning-card {
  background: var(--surface);
  border-radius: 20px;
  padding: 1.25rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  margin-bottom: 1rem;
  position: relative;
  overflow: hidden;
}

.warning-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
}

.warning-depression {
  border: 1px solid rgba(66, 165, 245, 0.2);
}

.warning-depression::before {
  background: linear-gradient(90deg, #64B5F6, #90CAF9, #64B5F6);
}

.warning-mania {
  border: 1px solid rgba(255, 152, 0, 0.2);
}

.warning-mania::before {
  background: linear-gradient(90deg, #FFB74D, #FF9800, #FFB74D);
}

.warning-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.warning-icon {
  font-size: 1.5rem;
}

.warning-name {
  color: var(--ink);
  font-weight: bold;
  font-size: 1rem;
  font-family: 'ZCOOL KuaiLe', cursive;
}

.warning-text {
  color: var(--secondary);
  font-size: 0.875rem;
  line-height: 1.7;
  margin: 0 0 1rem 0;
}

/* Zero Count */
.zero-info {
  background: var(--surface);
  border-radius: 16px;
  padding: 1.25rem;
  box-shadow: 8px 8px 16px #D1D9E6, -8px -8px 16px #FFFFFF;
  border: 1px solid white;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.zero-count {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: linear-gradient(135deg, #42A5F5, #1E88E5);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1.5rem;
  font-weight: bold;
  flex-shrink: 0;
  box-shadow: 0 4px 12px rgba(66, 165, 245, 0.3);
}

.zero-desc {
  color: var(--secondary);
  font-size: 0.8125rem;
  line-height: 1.6;
  margin: 0;
}

/* ===== Phase 1: Karmic Debt Cards ===== */
.karmic-section { margin-top: 1.5rem; }
.karmic-card {
  background: var(--surface);
  border-radius: 1rem;
  padding: 1.25rem;
  margin-bottom: 1rem;
  box-shadow: 6px 6px 12px #D1D9E6, -6px -6px 12px #FFFFFF;
  border-left: 4px solid #FF6B6B;
}
.karmic-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.75rem; }
.karmic-icon { font-size: 1.75rem; }
.karmic-title-group { display: flex; flex-direction: column; }
.karmic-number { font-size: 1.25rem; font-weight: 800; color: #FF6B6B; }
.karmic-theme { font-size: 0.875rem; color: var(--secondary); font-weight: 600; }
.karmic-challenge { font-size: 0.8125rem; color: var(--ink); line-height: 1.7; margin-bottom: 0.75rem; }
.karmic-growth { background: #F0FFF4; border-radius: 0.75rem; padding: 0.75rem; margin-bottom: 0.75rem; }
.growth-label { font-size: 0.8125rem; font-weight: 700; color: #38A169; }
.growth-text { font-size: 0.8125rem; color: var(--ink); line-height: 1.6; margin: 0.25rem 0 0; }

/* ===== Phase 1: Weakness Arrows ===== */
.weakness-section { margin-top: 1.5rem; }
.weakness-card {
  background: var(--surface);
  border-radius: 1rem;
  padding: 1.25rem;
  margin-bottom: 1rem;
  box-shadow: 6px 6px 12px #D1D9E6, -6px -6px 12px #FFFFFF;
}
.weakness-card.severity-high { border-left: 4px solid #E53E3E; }
.weakness-card.severity-medium { border-left: 4px solid #DD6B20; }
.weakness-header { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem; flex-wrap: wrap; }
.weakness-icon { font-size: 1.5rem; }
.weakness-name { font-weight: 700; font-size: 1rem; color: var(--ink); }
.weakness-en { font-size: 0.75rem; color: var(--secondary); font-style: italic; }
.weakness-condition { font-size: 0.75rem; color: #E53E3E; background: #FFF5F5; padding: 0.25rem 0.5rem; border-radius: 0.375rem; margin-bottom: 0.5rem; display: inline-block; }
.weakness-warning { font-size: 0.8125rem; color: var(--ink); line-height: 1.7; margin-bottom: 0.75rem; }

/* ===== Phase 1: Pinnacles Timeline ===== */
.pinnacles-section { margin-top: 1.5rem; }
.pinnacles-timeline { position: relative; padding-left: 0; }
.pinnacle-item { display: flex; gap: 1rem; margin-bottom: 0.5rem; }
.pinnacle-marker { display: flex; flex-direction: column; align-items: center; width: 20px; flex-shrink: 0; }
.pinnacle-dot { width: 14px; height: 14px; border-radius: 50%; background: #D1D9E6; border: 3px solid var(--surface); box-shadow: 0 0 0 2px #D1D9E6; transition: all 0.3s; }
.pinnacle-dot.active { background: #F59E0B; box-shadow: 0 0 0 2px #F59E0B, 0 0 8px rgba(245,158,11,0.4); }
.pinnacle-line { width: 2px; flex: 1; background: #E2E8F0; min-height: 20px; }
.pinnacle-content {
  flex: 1;
  background: var(--surface);
  border-radius: 0.75rem;
  padding: 1rem;
  box-shadow: 4px 4px 8px #D1D9E6, -4px -4px 8px #FFFFFF;
  margin-bottom: 0.5rem;
  transition: all 0.3s;
}
.pinnacle-current .pinnacle-content { border: 2px solid #F59E0B; background: #FFFBEB; }
.pinnacle-header { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.25rem; flex-wrap: wrap; }
.pinnacle-label { font-weight: 700; font-size: 0.9375rem; color: var(--ink); }
.pinnacle-keyword { font-size: 0.75rem; background: linear-gradient(135deg, #F59E0B, #D97706); color: white; padding: 0.125rem 0.5rem; border-radius: 1rem; font-weight: 600; }
.pinnacle-badge { font-size: 0.6875rem; background: #EF4444; color: white; padding: 0.125rem 0.375rem; border-radius: 0.25rem; font-weight: 700; animation: pulse 2s infinite; }
.pinnacle-age { font-size: 0.75rem; color: var(--secondary); margin-bottom: 0.375rem; }
.pinnacle-num-row { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.25rem; }
.pinnacle-num { font-weight: 700; font-size: 0.875rem; color: #D97706; }
.pinnacle-phase { font-size: 0.75rem; color: var(--secondary); }
.pinnacle-theme { font-size: 0.8125rem; font-weight: 600; color: var(--ink); margin: 0 0 0.25rem; }
.pinnacle-energy { font-size: 0.8125rem; color: var(--secondary); line-height: 1.6; margin: 0; }

/* ===== Phase 1: Health Hints ===== */
.health-section { margin-top: 1.5rem; }
.health-card {
  background: var(--surface);
  border-radius: 1rem;
  padding: 1.25rem;
  margin-bottom: 1rem;
  box-shadow: 6px 6px 12px #D1D9E6, -6px -6px 12px #FFFFFF;
  border-left: 4px solid #48BB78;
}
.health-header { display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.75rem; }
.health-element { font-size: 1.25rem; font-weight: 800; color: #48BB78; background: #F0FFF4; padding: 0.25rem 0.5rem; border-radius: 0.5rem; }
.health-organ { font-weight: 600; color: var(--ink); }
.health-season { font-size: 0.75rem; color: var(--secondary); background: #EDF2F7; padding: 0.125rem 0.5rem; border-radius: 1rem; }
.health-risk { margin-bottom: 0.75rem; }
.risk-label { font-size: 0.8125rem; font-weight: 700; color: #E53E3E; }
.risk-text { font-size: 0.8125rem; color: var(--ink); line-height: 1.6; margin: 0.25rem 0 0; }

/* ===== Phase 1: Flow Year Slider ===== */
.flow-year-slider { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem; justify-content: center; }
.slider-btn { background: var(--surface); border: none; border-radius: 50%; width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; cursor: pointer; box-shadow: 3px 3px 6px #D1D9E6, -3px -3px 6px #FFFFFF; font-size: 0.75rem; color: var(--secondary); transition: all 0.2s; }
.slider-btn:active { box-shadow: inset 3px 3px 6px #D1D9E6, inset -3px -3px 6px #FFFFFF; }
.slider-years { display: flex; gap: 0.25rem; }
.slider-year-item { padding: 0.375rem 0.625rem; border-radius: 0.5rem; font-size: 0.8125rem; font-weight: 600; cursor: pointer; color: var(--secondary); transition: all 0.2s; }
.slider-year-item.active { background: linear-gradient(135deg, #F59E0B, #D97706); color: white; box-shadow: 0 2px 8px rgba(245,158,11,0.3); }

/* ===== Phase 1: Synastry Module ===== */
.synastry-section { margin-top: 1.5rem; }
.synastry-input-card {
  background: var(--surface);
  border-radius: 1rem;
  padding: 1.25rem;
  box-shadow: 6px 6px 12px #D1D9E6, -6px -6px 12px #FFFFFF;
  text-align: center;
}
.synastry-desc { font-size: 0.875rem; color: var(--secondary); margin-bottom: 1rem; }
.synastry-inputs { display: flex; gap: 0.5rem; justify-content: center; margin-bottom: 1rem; }
.synastry-btn {
  background: linear-gradient(135deg, #EC4899, #8B5CF6);
  color: white; border: none; border-radius: 0.75rem;
  padding: 0.75rem 2rem; font-weight: 700; font-size: 0.9375rem;
  cursor: pointer; transition: all 0.3s;
}
.synastry-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.synastry-btn:not(:disabled):active { transform: scale(0.97); }
.synastry-result-card {
  background: var(--surface);
  border-radius: 1rem;
  padding: 1.25rem;
  margin-top: 1rem;
  box-shadow: 6px 6px 12px #D1D9E6, -6px -6px 12px #FFFFFF;
  border: 2px solid #E9D5FF;
}
.synastry-code-display { display: flex; align-items: center; justify-content: center; gap: 0.75rem; margin-bottom: 1rem; flex-wrap: wrap; }
.synastry-person { font-size: 1.25rem; font-weight: 800; color: #8B5CF6; }
.synastry-plus, .synastry-equals { font-size: 1rem; color: var(--secondary); font-weight: 600; }
.synastry-code { font-size: 2rem; font-weight: 900; color: #EC4899; }
.synastry-code.master { color: #F59E0B; text-shadow: 0 0 10px rgba(245,158,11,0.3); }
.synastry-dynamic { text-align: center; font-size: 1.125rem; font-weight: 700; color: var(--ink); margin-bottom: 1rem; }
.synastry-detail { display: flex; flex-direction: column; gap: 0.75rem; margin-bottom: 1rem; }
.synastry-block { background: #F0FFF4; border-radius: 0.75rem; padding: 0.75rem; }
.synastry-block.conflict { background: #FFF5F5; }
.block-label { font-size: 0.8125rem; font-weight: 700; display: block; margin-bottom: 0.25rem; }
.synastry-block p { font-size: 0.8125rem; color: var(--ink); line-height: 1.6; margin: 0; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* ===== Phase 2: Grid Glow Effects ===== */
.glow-line.talent-line {
  animation: talentPulse 3s ease-in-out infinite;
}

@keyframes talentPulse {
  0%, 100% { opacity: 0.4; stroke-width: 6; }
  50% { opacity: 0.8; stroke-width: 10; }
}

.weakness-line {
  animation: weaknessFlicker 2s ease-in-out infinite;
  stroke-dasharray: 6 8;
}

@keyframes weaknessFlicker {
  0%, 100% { opacity: 0.2; }
  30% { opacity: 0.5; }
  60% { opacity: 0.15; }
  80% { opacity: 0.45; }
}

/* Inactive (missing) grid cells get dimmed */
.grid-cell-front:not(.active) {
  opacity: 0.55;
  filter: grayscale(0.3);
  transition: opacity 0.4s, filter 0.4s;
}

.grid-cell-front:not(.active) .grid-number {
  color: #C8CED6;
}

/* Current pinnacle enhanced glow */
.pinnacle-dot.active {
  animation: pinnacleDotPulse 2s ease-in-out infinite;
}

@keyframes pinnacleDotPulse {
  0%, 100% { box-shadow: 0 0 0 2px #F59E0B, 0 0 8px rgba(245,158,11,0.4); }
  50% { box-shadow: 0 0 0 4px rgba(245,158,11,0.3), 0 0 16px rgba(245,158,11,0.6); }
}

/* Radar section polish */
.radar-section {
  width: 100%;
  padding: 0 1.5rem;
  margin-bottom: 2rem;
  animation: fadeInUp 0.6s ease-out forwards;
  animation-delay: 0.35s;
  opacity: 0;
}

.radar-desc {
  color: var(--secondary);
  font-size: 0.875rem;
  margin: 0 0 0.5rem 0.25rem;
}

.radar-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  justify-content: center;
  margin-top: 0.5rem;
}

.legend-item {
  font-size: 0.75rem;
  color: var(--secondary);
  padding: 0.25rem 0.5rem;
  background: rgba(0,0,0,0.03);
  border-radius: 0.25rem;
}

/* === Mobile 375px Adaptation === */
@media (max-width: 640px) {
  .back-btn {
    top: 1rem;
    left: 1rem;
    width: 2.5rem;
    height: 2.5rem;
  }
  .mascot-header {
    padding-top: 4.5rem !important;
  }
  .date-input-container {
    padding: 0 0.75rem !important;
    gap: 0.5rem !important;
    width: 100%;
    box-sizing: border-box;
  }
  .date-input-container > * {
    min-width: 0;
  }
}

/* === Direction 1: Lo-Shu Nine Palace Override === */
.nine-numbers-container {
  background: var(--bg-canvas, #f6f3ec);
  background-image: radial-gradient(rgba(31, 35, 38, 0.025) 1px, transparent 0);
  background-size: 24px 24px;
  color: var(--text-primary, #1f2326);
  font-family: var(--font-sans-clean);
}
.back-btn {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.18));
  color: var(--text-primary, #1f2326);
  box-shadow: var(--shadow-scroll);
}
.back-btn:hover {
  background: var(--bg-subtle, #efeae0);
}
.mascot-header {
  max-width: 560px;
  margin: 4.5rem auto 2rem;
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14));
  border-radius: 20px;
  padding: 2.5rem 2rem;
  box-shadow: var(--shadow-scroll);
}
.loshu-emblem {
  width: 76px;
  height: 76px;
  margin: 0 auto 1.1rem;
  color: var(--brand-gold, #b5853b);
}
.loshu-svg {
  width: 100%;
  height: 100%;
}
.nn-masthead {
  text-align: center;
  margin-bottom: 1.75rem;
}
.nn-seal-tag {
  font-size: 11px;
  padding: 3px 8px;
  margin-bottom: 0.5rem;
}
.nn-title {
  font-family: var(--font-serif-ink);
  font-size: 1.75rem;
  font-weight: 600;
  letter-spacing: 0.16em;
  color: var(--text-primary, #1f2326);
  margin: 0.25rem 0 0.45rem;
}
.nn-subtitle {
  font-size: 0.85rem;
  color: var(--text-muted, #757c82);
  margin: 0;
}
.date-input {
  background: var(--bg-canvas, #f6f3ec) !important;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16)) !important;
  border-radius: 12px !important;
  color: var(--text-primary, #1f2326) !important;
  font-family: var(--font-serif-ink);
}
.date-input:focus {
  border-color: var(--brand-gold, #b5853b) !important;
  background: var(--bg-surface, #fcfbf8) !important;
  box-shadow: 0 0 0 3px rgba(181, 133, 59, 0.14) !important;
}
.unlock-btn {
  width: 100%;
  margin-top: 1.25rem;
  background: var(--brand-gold, #b5853b) !important;
  color: #fcfbf8 !important;
  border: none !important;
  border-radius: 12px !important;
  font-family: var(--font-serif-ink);
  letter-spacing: 0.16em;
  box-shadow: 0 8px 20px -10px rgba(181, 133, 59, 0.65) !important;
}
.unlock-btn:hover:not(:disabled) {
  background: var(--raw-ochre-hover, #996e2c) !important;
}
.nn-modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(31, 35, 38, 0.45);
  backdrop-filter: blur(4px);
  padding: 1rem;
}
.nn-modal-card {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  border-radius: 18px;
  padding: 2rem 1.75rem;
  max-width: 22rem;
  width: 100%;
  text-align: center;
  box-shadow: var(--shadow-scroll-hover);
}
.nn-modal-seal {
  font-size: 11px;
  padding: 3px 8px;
  margin-bottom: 0.75rem;
}
.nn-modal-title {
  font-family: var(--font-serif-ink);
  font-size: 1.2rem;
  font-weight: 600;
  color: var(--text-primary, #1f2326);
  margin: 0 0 0.45rem;
}
.nn-modal-badge {
  font-size: 0.875rem;
  color: var(--text-secondary, #4a5056);
  margin: 0 0 0.25rem;
}
.nn-modal-badge span {
  font-weight: 700;
  color: var(--brand-gold, #b5853b);
}
.nn-modal-hint {
  font-size: 0.75rem;
  color: var(--text-muted, #757c82);
  margin: 0 0 1.35rem;
}
.nn-modal-actions {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
}
.nn-btn-primary {
  width: 100%;
  padding: 0.75rem 1.25rem;
  background: var(--brand-gold, #b5853b);
  color: #fcfbf8;
  border: none;
  border-radius: 10px;
  font-family: var(--font-serif-ink);
  letter-spacing: 0.08em;
  cursor: pointer;
}
.nn-btn-secondary {
  width: 100%;
  padding: 0.7rem 1.25rem;
  background: var(--bg-subtle, #efeae0);
  color: var(--text-secondary, #4a5056);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  border-radius: 10px;
  cursor: pointer;
}
.loading-glass-card {
  background: var(--bg-surface, #fcfbf8) !important;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14)) !important;
  color: var(--text-primary, #1f2326) !important;
}
.loading-blobs {
  opacity: 0.22;
}
</style>
