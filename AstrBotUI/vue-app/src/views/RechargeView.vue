<template>
  <div class="recharge-page">
    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">
      <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
      </svg>
    </button>

    <!-- 顶部余额展示 -->
    <section class="balance-hero">
      <div class="hero-glow hero-glow-1"></div>
      <div class="hero-glow hero-glow-2"></div>
      <div class="hero-content">
        <div class="balance-label">
          <Coins :size="18" />
          <span>墨币余额</span>
        </div>
        <h1 class="balance-number">{{ balance }}</h1>
        <p class="balance-hint" v-if="membershipInfo?.is_active">
          <Crown :size="12" />
          墨灵契约生效中
        </p>
      </div>
    </section>

    <!-- 充值阶梯 -->
    <section class="section-block">
      <h2 class="section-title">
        <Zap :size="16" />
        充值墨币
      </h2>
      <div class="tier-grid">
        <button
          v-for="(tier, key) in rechargeTiers"
          :key="key"
          :class="['tier-card', { 'tier-popular': tier.tag, 'tier-selected': selectedPlan === key }]"
          @click="selectPlan(key as string)"
        >
          <span v-if="tier.tag" class="tier-tag">{{ tier.tag }}</span>
          <div class="tier-price">
            <span class="tier-rmb">¥</span>
            <span class="tier-amount">{{ tier.amount_rmb }}</span>
          </div>
          <div class="tier-coins">
            <Coins :size="14" />
            <span>{{ tier.coins }} 墨币</span>
          </div>
          <div v-if="tier.bonus > 0" class="tier-bonus">
            <Gift :size="12" />
            <span>赠送 {{ tier.bonus }}</span>
          </div>
          <p class="tier-desc">{{ tier.description }}</p>
        </button>
      </div>
    </section>

    <!-- 墨灵契约 (会员) -->
    <section class="section-block">
      <h2 class="section-title">
        <Crown :size="16" />
        墨灵契约
      </h2>


      <!-- 月卡 / 季卡 / 年卡 切换 -->
      <div class="plan-switcher">
        <button
          v-if="membershipPlans.monthly"
          :class="['plan-tab', { active: selectedPlan === 'monthly' }]"
          @click="selectPlan('monthly')"
        >
          <span class="plan-tab-name">月卡</span>
          <span class="plan-tab-price">¥28/月</span>
        </button>
        <button
          v-if="membershipPlans.quarterly"
          :class="['plan-tab', { active: selectedPlan === 'quarterly' }]"
          @click="selectPlan('quarterly')"
        >
          <span class="plan-tab-name">季卡</span>
          <span class="plan-tab-price">¥68/季</span>
          <span class="plan-save-tag">省 19%</span>
        </button>
        <button
          v-if="membershipPlans.yearly"
          :class="['plan-tab plan-tab-highlight', { active: selectedPlan === 'yearly' }]"
          @click="selectPlan('yearly')"
        >
          <span class="plan-hot-badge">🔥 性价比之王</span>
          <span class="plan-tab-name">年卡</span>
          <span class="plan-tab-price">¥228/年</span>
          <span class="plan-save-tag">省 32%</span>
          <span class="plan-daily-hint">每日低至 ¥0.62</span>
        </button>
      </div>

      <!-- VIP 特权亮点 -->
      <div class="vip-highlight-bar">
        <span class="vip-highlight-item">✨ 全站 AI 功能八折</span>
        <span class="vip-highlight-item">🎁 每月赠送 600 墨币</span>
      </div>

      <!-- 会员特权列表 -->
      <div class="privileges-list">
        <div v-for="(priv, idx) in privileges" :key="idx" class="priv-item">
          <span class="priv-icon">{{ priv.icon }}</span>
          <div class="priv-text">
            <span class="priv-title">{{ priv.title }}</span>
            <span class="priv-desc">{{ priv.desc }}</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 功能定价一览 -->
    <section class="section-block">
      <h2 class="section-title">
        <Layers :size="16" />
        功能定价
      </h2>
      <div class="price-list">
        <div v-for="(fp, key) in featurePrices" :key="key" class="price-row">
          <span class="price-emoji">{{ fp.emoji }}</span>
          <span class="price-name">{{ fp.name }}</span>
          <span class="price-coins-wrap">
            <span class="price-coins">
              <Coins :size="12" />
              {{ fp.coins }}
            </span>
            <span class="price-vip" v-if="fp.coins > 0">VIP: {{ Math.floor(fp.coins * 0.8) }}</span>
          </span>
        </div>
      </div>
    </section>

    <!-- 底部支付按钮 -->
    <div class="pay-bar" v-if="selectedPlan">
      <div class="pay-summary">
        <span class="pay-plan-name">{{ selectedPlanName }}</span>
        <span class="pay-total">¥{{ selectedPlanPrice }}</span>
      </div>
      <div class="pay-actions">
        <div class="pay-method-toggle">
          <button :class="['method-btn', { active: paymentType === 'wechat' }]" @click="paymentType = 'wechat'">
            📱 微信
          </button>
          <button :class="['method-btn', { active: paymentType === 'alipay' }]" @click="paymentType = 'alipay'">
            💳 支付宝
          </button>
        </div>
        <button class="pay-btn" @click="handlePay" :disabled="isPaying">
          <Loader2 v-if="isPaying" :size="18" class="animate-spin" />
          <template v-else>
            <CreditCard :size="18" />
            立即支付
          </template>
        </button>
      </div>
    </div>

    <!-- 支付弹窗 -->
    <div v-if="showPayModal" class="modal-overlay" @click.self="closePayModal">
      <div class="pay-modal">
        <button class="modal-close" @click="closePayModal">✕</button>
        <h3 class="modal-title">完成支付</h3>
        <p class="modal-desc">请在新窗口中完成支付</p>
        <div class="modal-status">
          <Loader2 :size="24" class="animate-spin" />
          <span>等待支付结果...</span>
        </div>
        <button class="modal-done-btn" @click="checkPayResult">我已完成支付</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  Coins, Crown, Zap, Gift, Sparkles, Layers,
  CreditCard, Loader2
} from 'lucide-vue-next'
import api from '../services/api'

const router = useRouter()

// 返回上一页
function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/dashboard')
  }
}

// State
const balance = ref(0)
const rechargeTiers = ref<Record<string, any>>({})
const membershipPlans = ref<Record<string, any>>({})
const featurePrices = ref<Record<string, any>>({})
const privileges = ref<any[]>([])
const membershipInfo = ref<any>(null)
const selectedPlan = ref<string | null>(null)
const isPaying = ref(false)
const showPayModal = ref(false)
const currentOrderNo = ref('')
const paymentType = ref<'wechat' | 'alipay'>('wechat')
let pollTimer: ReturnType<typeof setInterval> | null = null

// 检测移动端，默认使用支付宝
const isMobile = /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent)
if (isMobile) {
  paymentType.value = 'alipay'
}

// Computed
const selectedPlanName = computed(() => {
  if (!selectedPlan.value) return ''
  const tier = rechargeTiers.value[selectedPlan.value]
  if (tier) return `${tier.name}充值包 · ${tier.coins + (tier.bonus || 0)} 墨币`
  const plan = membershipPlans.value[selectedPlan.value]
  if (plan) return plan.name
  return ''
})

const selectedPlanPrice = computed(() => {
  if (!selectedPlan.value) return '0'
  const tier = rechargeTiers.value[selectedPlan.value]
  if (tier) return tier.amount_rmb
  const plan = membershipPlans.value[selectedPlan.value]
  if (plan) return plan.amount_rmb
  return '0'
})

// Methods
function selectPlan(key: string) {
  selectedPlan.value = selectedPlan.value === key ? null : key
}

async function loadData() {
  try {
    // 加载墨币余额
    const coinRes = await api.metaphysics.getInkCoins()
    if (coinRes.ok && coinRes.data) {
      balance.value = (coinRes.data as any).balance || 0
    }

    // 加载充值方案
    const planRes = await (api as any).payment.getRechargePlans()
    if (planRes.ok && planRes.data) {
      const d = planRes.data as any
      rechargeTiers.value = d.recharge_tiers || {}
      membershipPlans.value = d.membership_plans || {}
      featurePrices.value = d.feature_prices || {}
      privileges.value = d.membership_privileges || []
      membershipInfo.value = d.membership_status || null
    }
  } catch (err) {
    console.error('[RechargeView] Failed to load data:', err)
  }
}

async function handlePay() {
  if (!selectedPlan.value || isPaying.value) return
  isPaying.value = true

  try {
    const res = await (api as any).payment.createOrder({
      plan_key: selectedPlan.value,
      payment_type: paymentType.value,
    })

    if (res.ok && res.data) {
      const { order, pay_url, payment_type: respPayType } = res.data as any
      currentOrderNo.value = order.order_no

      if (pay_url) {
        // 移动端支付宝：直接跳转 WAP 支付页
        if (isMobile && respPayType === 'alipay') {
          window.location.href = pay_url
          // 返回后轮询订单状态
          startPolling()
        } else {
          // PC 或微信：新窗口扫码
          window.open(pay_url, '_blank')
          showPayModal.value = true
          startPolling()
        }
      } else {
        alert(res.data.message || '支付网关未配置，请联系管理员')
      }
    } else {
      alert('创建订单失败，请稍后重试')
    }
  } catch (err: any) {
    // 付款失败不跳转，停留在当前页面
    if (err?.response?.status === 401) {
      alert('登录已过期，请重新登录后再试')
    } else {
      alert(err.message || '支付请求失败')
    }
  } finally {
    isPaying.value = false
  }
}

function startPolling() {
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = setInterval(async () => {
    try {
      const res = await (api as any).payment.getOrderStatus(currentOrderNo.value)
      if (res.ok && res.data?.order?.status === 'paid') {
        onPaySuccess()
      }
    } catch { /* keep polling */ }
  }, 3000)
}

function onPaySuccess() {
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = null
  showPayModal.value = false
  alert('🎉 支付成功！墨币已到账')
  loadData()
  selectedPlan.value = null
}

async function checkPayResult() {
  try {
    const res = await (api as any).payment.getOrderStatus(currentOrderNo.value)
    if (res.ok && res.data?.order?.status === 'paid') {
      onPaySuccess()
    } else {
      alert('暂未收到支付确认，请稍候或联系客服')
    }
  } catch {
    alert('查询失败，请稍后重试')
  }
}

function closePayModal() {
  showPayModal.value = false
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = null
}

onMounted(() => {
  loadData()
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})
</script>

<style scoped>
/* ========== 返回按钮 ========== */
.back-btn {
  position: fixed;
  top: 2rem;
  left: 2rem;
  z-index: 100;
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  color: #e2e8f0;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateX(-4px);
  box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);
}

.back-btn svg {
  width: 1.25rem;
  height: 1.25rem;
}

/* ========== Page Container ========== */
.recharge-page {
  min-height: 100vh;
  padding-top: 7rem;
  padding-bottom: 8rem;
  background: linear-gradient(160deg, #0f0f1a 0%, #1a1025 40%, #0d0d1f 100%);
  font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  color: #e2e8f0;
}

.recharge-page::before {
  content: '';
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 7rem;
  background: linear-gradient(160deg, #0f0f1a 0%, #1a1025 40%, #0d0d1f 100%);
  z-index: 90;
  pointer-events: none;
}

/* ========== Balance Hero ========== */
.balance-hero {
  position: relative;
  margin: 0 1.25rem 2rem;
  padding: 2rem 1.5rem;
  border-radius: 1.5rem;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(236, 72, 153, 0.12) 100%);
  border: 1px solid rgba(139, 92, 246, 0.2);
  overflow: hidden;
}

.hero-glow {
  position: absolute;
  width: 12rem;
  height: 12rem;
  border-radius: 50%;
  filter: blur(4rem);
  pointer-events: none;
  opacity: 0.4;
}

.hero-glow-1 {
  top: -4rem;
  right: -3rem;
  background: rgba(139, 92, 246, 0.5);
}

.hero-glow-2 {
  bottom: -4rem;
  left: -3rem;
  background: rgba(236, 72, 153, 0.3);
}

.hero-content {
  position: relative;
  z-index: 1;
  text-align: center;
}

.balance-label {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  color: rgba(226, 232, 240, 0.7);
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
}

.balance-number {
  font-size: 3rem;
  font-weight: 800;
  background: linear-gradient(135deg, #c4b5fd, #f9a8d4);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1.2;
}

.balance-hint {
  display: inline-flex;
  align-items: center;
  gap: 0.375rem;
  margin-top: 0.75rem;
  padding: 0.25rem 0.75rem;
  background: rgba(250, 204, 21, 0.15);
  border: 1px solid rgba(250, 204, 21, 0.3);
  border-radius: 9999px;
  font-size: 0.75rem;
  color: #fbbf24;
}

/* ========== Section ========== */
.section-block {
  margin: 0 1.25rem 2rem;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1rem;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 1rem;
  letter-spacing: 0.02em;
}

/* ========== Tier Grid ========== */
.tier-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.875rem;
}

.tier-card {
  position: relative;
  padding: 1.25rem 1rem;
  border-radius: 1.25rem;
  background: rgba(255, 255, 255, 0.04);
  border: 1.5px solid rgba(255, 255, 255, 0.08);
  text-align: center;
  cursor: pointer;
  transition: all 0.25s ease;
  color: #e2e8f0;
  outline: none;
}

.tier-card:hover {
  background: rgba(255, 255, 255, 0.07);
  border-color: rgba(139, 92, 246, 0.3);
  transform: translateY(-2px);
}

.tier-selected {
  border-color: rgba(139, 92, 246, 0.6) !important;
  background: rgba(139, 92, 246, 0.1) !important;
  box-shadow: 0 0 20px rgba(139, 92, 246, 0.15);
}

.tier-popular {
  border-color: rgba(236, 72, 153, 0.4);
  background: rgba(236, 72, 153, 0.06);
}

.tier-tag {
  position: absolute;
  top: -0.5rem;
  right: 0.75rem;
  padding: 0.125rem 0.625rem;
  background: linear-gradient(135deg, #ec4899, #8b5cf6);
  color: white;
  font-size: 0.625rem;
  font-weight: 700;
  border-radius: 9999px;
  letter-spacing: 0.05em;
}

.tier-price {
  margin-bottom: 0.5rem;
}

.tier-rmb {
  font-size: 0.875rem;
  color: #c4b5fd;
  vertical-align: super;
}

.tier-amount {
  font-size: 2rem;
  font-weight: 800;
  color: #f1f5f9;
}

.tier-coins {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.375rem;
  font-size: 0.8125rem;
  color: #c4b5fd;
  margin-bottom: 0.25rem;
}

.tier-bonus {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.125rem 0.5rem;
  background: rgba(250, 204, 21, 0.12);
  border-radius: 9999px;
  font-size: 0.6875rem;
  color: #fbbf24;
  margin-bottom: 0.375rem;
}

.tier-desc {
  font-size: 0.6875rem;
  color: rgba(226, 232, 240, 0.5);
  margin: 0;
}

/* ========== VIP First Month ========== */
.vip-first-card {
  position: relative;
  display: flex;
  align-items: center;
  padding: 1.25rem 1.5rem;
  border-radius: 1.25rem;
  background: linear-gradient(135deg, rgba(250, 204, 21, 0.08) 0%, rgba(236, 72, 153, 0.08) 100%);
  border: 1.5px solid rgba(250, 204, 21, 0.25);
  margin-bottom: 1rem;
  cursor: pointer;
  transition: all 0.25s ease;
  overflow: hidden;
}

.vip-first-card:hover {
  border-color: rgba(250, 204, 21, 0.5);
  transform: translateY(-2px);
}

.vip-first-card.tier-selected {
  border-color: rgba(250, 204, 21, 0.6) !important;
  background: rgba(250, 204, 21, 0.12) !important;
  box-shadow: 0 0 20px rgba(250, 204, 21, 0.1);
}

.first-badge {
  position: absolute;
  top: 0;
  left: 0;
  padding: 0.125rem 0.625rem 0.125rem 0.5rem;
  background: linear-gradient(135deg, #f59e0b, #ef4444);
  color: white;
  font-size: 0.5625rem;
  font-weight: 700;
  border-radius: 0 0 0.75rem 0;
  letter-spacing: 0.06em;
}

.first-content {
  flex: 1;
}

.first-label {
  font-size: 0.75rem;
  color: #fbbf24;
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.first-price {
  display: flex;
  align-items: baseline;
  gap: 0.25rem;
}

.first-rmb {
  font-size: 0.875rem;
  color: #fbbf24;
}

.first-amount {
  font-size: 2rem;
  font-weight: 800;
  color: #fbbf24;
}

.first-original {
  font-size: 0.75rem;
  color: rgba(226, 232, 240, 0.4);
  text-decoration: line-through;
  margin-left: 0.375rem;
}

.first-desc {
  font-size: 0.6875rem;
  color: rgba(226, 232, 240, 0.5);
  margin: 0.25rem 0 0;
}

.first-sparkle {
  color: #fbbf24;
  opacity: 0.6;
  flex-shrink: 0;
}

/* ========== Plan Switcher ========== */
.plan-switcher {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.plan-tab {
  position: relative;
  padding: 1rem 0.75rem;
  border-radius: 1rem;
  background: rgba(255, 255, 255, 0.04);
  border: 1.5px solid rgba(255, 255, 255, 0.08);
  text-align: center;
  cursor: pointer;
  transition: all 0.25s ease;
  color: #e2e8f0;
  outline: none;
}

.plan-tab:hover {
  border-color: rgba(139, 92, 246, 0.3);
}

.plan-tab.active {
  border-color: rgba(139, 92, 246, 0.6);
  background: rgba(139, 92, 246, 0.1);
  box-shadow: 0 0 16px rgba(139, 92, 246, 0.12);
}

/* 年卡高亮样式 */
.plan-tab-highlight {
  border-color: rgba(250, 204, 21, 0.35);
  background: rgba(250, 204, 21, 0.06);
}

.plan-tab-highlight:hover {
  border-color: rgba(250, 204, 21, 0.55);
}

.plan-tab-highlight.active {
  border-color: rgba(250, 204, 21, 0.7);
  background: rgba(250, 204, 21, 0.12);
  box-shadow: 0 0 24px rgba(250, 204, 21, 0.15);
}

.plan-hot-badge {
  display: block;
  font-size: 0.625rem;
  font-weight: 700;
  color: #fbbf24;
  margin-bottom: 0.25rem;
  letter-spacing: 0.02em;
}

.plan-tab-name {
  display: block;
  font-size: 0.875rem;
  font-weight: 700;
  margin-bottom: 0.25rem;
}

.plan-tab-price {
  display: block;
  font-size: 0.75rem;
  color: #c4b5fd;
}

.plan-daily-hint {
  display: block;
  font-size: 0.5625rem;
  color: rgba(250, 204, 21, 0.8);
  margin-top: 0.25rem;
}

.plan-save-tag {
  position: absolute;
  top: -0.375rem;
  right: 0.625rem;
  padding: 0.0625rem 0.5rem;
  background: linear-gradient(135deg, #10b981, #34d399);
  color: white;
  font-size: 0.5625rem;
  font-weight: 700;
  border-radius: 9999px;
}

/* ========== VIP Highlight Bar ========== */
.vip-highlight-bar {
  display: flex;
  justify-content: center;
  gap: 1.5rem;
  padding: 0.625rem 1rem;
  margin-bottom: 1.25rem;
  border-radius: 0.75rem;
  background: linear-gradient(135deg, rgba(139, 92, 246, 0.08) 0%, rgba(250, 204, 21, 0.06) 100%);
  border: 1px solid rgba(139, 92, 246, 0.12);
}

.vip-highlight-item {
  font-size: 0.75rem;
  font-weight: 600;
  color: #c4b5fd;
  letter-spacing: 0.02em;
}

/* ========== Privileges ========== */
.privileges-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.priv-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.875rem 1rem;
  border-radius: 1rem;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.06);
}

.priv-icon {
  font-size: 1.25rem;
  flex-shrink: 0;
  margin-top: 0.125rem;
}

.priv-text {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.priv-title {
  font-size: 0.8125rem;
  font-weight: 600;
  color: #f1f5f9;
}

.priv-desc {
  font-size: 0.6875rem;
  color: rgba(226, 232, 240, 0.5);
  line-height: 1.4;
}

/* ========== Feature Prices ========== */
.price-list {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.price-row {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  padding: 0.625rem 0.875rem;
  border-radius: 0.875rem;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.price-emoji {
  font-size: 1.125rem;
  flex-shrink: 0;
}

.price-name {
  flex: 1;
  font-size: 0.8125rem;
  color: #e2e8f0;
}

.price-coins-wrap {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.125rem;
}

.price-coins {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.8125rem;
  font-weight: 600;
  color: #c4b5fd;
  white-space: nowrap;
}

.price-vip {
  font-size: 0.5625rem;
  font-weight: 700;
  color: #fbbf24;
  background: rgba(250, 204, 21, 0.1);
  padding: 0.0625rem 0.375rem;
  border-radius: 9999px;
  white-space: nowrap;
}

/* ========== Pay Bar ========== */
.pay-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem 1.25rem;
  background: rgba(15, 15, 26, 0.95);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-top: 1px solid rgba(139, 92, 246, 0.2);
  z-index: 100;
  max-width: 100%;
  gap: 0.75rem;
}

.pay-actions {
  display: flex;
  align-items: center;
  gap: 0.625rem;
}

.pay-method-toggle {
  display: flex;
  gap: 0.375rem;
}

.method-btn {
  padding: 0.375rem 0.75rem;
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  background: rgba(255, 255, 255, 0.04);
  color: rgba(226, 232, 240, 0.6);
  font-size: 0.6875rem;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.method-btn.active {
  border-color: rgba(139, 92, 246, 0.5);
  background: rgba(139, 92, 246, 0.15);
  color: #c4b5fd;
}

.method-btn:hover {
  border-color: rgba(139, 92, 246, 0.3);
}

.pay-summary {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
}

.pay-plan-name {
  font-size: 0.75rem;
  color: rgba(226, 232, 240, 0.6);
}

.pay-total {
  font-size: 1.5rem;
  font-weight: 800;
  color: #f1f5f9;
}

.pay-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 2rem;
  background: linear-gradient(135deg, #8b5cf6, #ec4899);
  color: white;
  border: none;
  border-radius: 9999px;
  font-size: 0.9375rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 4px 16px rgba(139, 92, 246, 0.3);
}

.pay-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 24px rgba(139, 92, 246, 0.4);
}

.pay-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

/* ========== Modal ========== */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
}

.pay-modal {
  position: relative;
  width: 90%;
  max-width: 22rem;
  padding: 2rem 1.5rem;
  border-radius: 1.5rem;
  background: #1e1b2e;
  border: 1px solid rgba(139, 92, 246, 0.3);
  text-align: center;
}

.modal-close {
  position: absolute;
  top: 0.75rem;
  right: 0.75rem;
  width: 2rem;
  height: 2rem;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.05);
  border: none;
  color: #94a3b8;
  cursor: pointer;
  font-size: 0.875rem;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-title {
  font-size: 1.125rem;
  font-weight: 700;
  color: #f1f5f9;
  margin-bottom: 0.5rem;
}

.modal-desc {
  font-size: 0.8125rem;
  color: rgba(226, 232, 240, 0.6);
  margin-bottom: 1.5rem;
}

.modal-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  color: #c4b5fd;
  font-size: 0.875rem;
  margin-bottom: 1.5rem;
}

.modal-done-btn {
  width: 100%;
  padding: 0.75rem;
  border-radius: 9999px;
  background: rgba(139, 92, 246, 0.15);
  border: 1px solid rgba(139, 92, 246, 0.3);
  color: #c4b5fd;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.modal-done-btn:hover {
  background: rgba(139, 92, 246, 0.25);
}

/* ========== Animations ========== */
.animate-spin {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* ========== Responsive ========== */
@media (min-width: 768px) {
  .recharge-page {
    max-width: 32rem;
    margin: 0 auto;
  }
}

/* === Direction A: Song-Dynasty Editorial Scroll Override === */
.recharge-page {
  padding-top: 5.5rem;
  background: var(--bg-canvas, #f6f3ec);
  background-image: radial-gradient(rgba(31, 35, 38, 0.025) 1px, transparent 0);
  background-size: 24px 24px;
  color: var(--text-primary, #1f2326);
  font-family: var(--font-sans-clean);
}
.recharge-page::before {
  height: 4.5rem;
  background: rgba(246, 243, 236, 0.92);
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
.balance-hero {
  max-width: 44rem;
  margin: 0 auto 2rem;
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  box-shadow: var(--shadow-scroll);
  border-radius: var(--radius-card, 16px);
}
.hero-glow {
  display: none;
}
.balance-label {
  color: var(--text-muted, #757c82);
  font-family: var(--font-serif-ink);
}
.balance-number {
  background: none;
  -webkit-text-fill-color: var(--text-primary, #1f2326);
  color: var(--text-primary, #1f2326);
  font-family: var(--font-serif-ink);
}
.balance-hint {
  background: rgba(181, 133, 59, 0.12);
  color: var(--brand-gold, #b5853b);
  border: 1px solid rgba(181, 133, 59, 0.3);
}
.section-block {
  max-width: 44rem;
  margin-left: auto;
  margin-right: auto;
}
.section-title {
  font-family: var(--font-serif-ink);
  color: var(--text-primary, #1f2326);
  letter-spacing: 0.08em;
}
.tier-card,
.plan-tab,
.privileges-list,
.price-list {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  color: var(--text-primary, #1f2326);
  box-shadow: var(--shadow-scroll);
}
.tier-card:hover,
.plan-tab:hover {
  border-color: var(--border-hairline-strong, rgba(31, 35, 38, 0.22));
}
.tier-card.tier-selected,
.plan-tab.active {
  background: rgba(79, 114, 103, 0.07);
  border-color: var(--brand-celadon, #4f7267);
  box-shadow: 0 0 0 1px var(--brand-celadon, #4f7267);
}
.tier-tag,
.plan-hot-badge {
  background: var(--brand-seal, #b8433e);
  color: #fcfbf8;
}
.tier-price,
.tier-amount,
.plan-tab-name,
.priv-title,
.price-name {
  color: var(--text-primary, #1f2326);
}
.tier-coins,
.price-coins {
  color: var(--brand-gold, #b5853b);
}
.tier-bonus,
.plan-save-tag {
  background: rgba(79, 114, 103, 0.12);
  color: var(--brand-celadon, #4f7267);
}
.tier-desc,
.plan-tab-price,
.plan-daily-hint,
.priv-desc {
  color: var(--text-muted, #757c82);
}
.vip-highlight-bar {
  background: rgba(181, 133, 59, 0.1);
  border: 1px solid rgba(181, 133, 59, 0.28);
  color: var(--text-primary, #1f2326);
}
.price-row {
  border-bottom-color: var(--border-hairline, rgba(31, 35, 38, 0.08));
}
.pay-bar {
  background: rgba(252, 251, 248, 0.96);
  border-top: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.14));
  color: var(--text-primary, #1f2326);
}
.pay-plan-name {
  color: var(--text-secondary, #4a5056);
}
.pay-total {
  color: var(--brand-seal, #b8433e);
  font-family: var(--font-serif-ink);
}
.method-btn {
  background: var(--bg-subtle, #efeae0);
  color: var(--text-secondary, #4a5056);
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
}
.method-btn.active {
  background: var(--text-primary, #1f2326);
  color: #fcfbf8;
  border-color: var(--text-primary, #1f2326);
}
.pay-btn,
.modal-done-btn {
  background: var(--brand-seal, #b8433e);
  color: #fcfbf8;
}
.pay-btn:hover,
.modal-done-btn:hover {
  background: var(--brand-seal-hover, #9c3530);
}
.pay-modal {
  background: var(--bg-surface, #fcfbf8);
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  color: var(--text-primary, #1f2326);
}
.modal-title {
  font-family: var(--font-serif-ink);
  color: var(--text-primary, #1f2326);
}
.modal-desc,
.modal-status {
  color: var(--text-muted, #757c82);
}

/* === Mobile 375px Adaptation === */
.recharge-page {
  padding-left: 1rem;
  padding-right: 1rem;
}
.vip-highlight-bar {
  flex-wrap: wrap;
  gap: 0.65rem 1rem;
}
@media (max-width: 540px) {
  .back-btn {
    top: 1rem;
    left: 1rem;
  }
  .recharge-page {
    padding-top: 4.5rem;
    padding-bottom: 10.5rem;
  }
  .plan-switcher {
    grid-template-columns: 1fr;
  }
  .pay-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 0.65rem;
    padding: 0.75rem 1rem calc(0.75rem + env(safe-area-inset-bottom));
  }
  .pay-summary {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
  }
  .pay-actions {
    width: 100%;
    justify-content: space-between;
    gap: 0.5rem;
  }
  .pay-btn {
    flex: 1;
    padding: 0.65rem 1rem;
    justify-content: center;
  }
}
</style>
