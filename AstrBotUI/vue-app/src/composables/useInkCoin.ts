/**
 * 墨币消费 Composable
 * 统一处理墨币查询、消费确认、扣款等逻辑
 */
import { ref, computed } from 'vue'
import api from '@/services/api'

export interface FeaturePriceInfo {
  feature_key: string
  feature_name: string
  price: number
  original_price: number
  has_discount: boolean
  discount_rate: number
  can_afford: boolean
  current_balance: number
  is_free: boolean
}

export interface ConsumeResult {
  success: boolean
  message: string
  balance: number
  cost: number
  transaction_id?: number
  feature_name?: string
  shortage?: number
}

export function useInkCoin() {
  const balance = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  /**
   * 获取墨币余额
   */
  const fetchBalance = async () => {
    try {
      loading.value = true
      error.value = null
      
      const response = await api.inkCoin.getBalance()
      
      if (response.ok && response.data) {
        balance.value = response.data.balance
        return response.data
      }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '获取余额失败'
      console.error('Failed to fetch balance:', err)
    } finally {
      loading.value = false
    }
  }

  /**
   * 检查功能价格（考虑会员折扣）
   */
  const checkPrice = async (featureKey: string): Promise<FeaturePriceInfo | null> => {
    try {
      loading.value = true
      error.value = null
      
      const response = await api.inkCoin.checkPrice(featureKey)
      
      if (response.ok && response.data) {
        balance.value = response.data.current_balance
        return response.data as FeaturePriceInfo
      }
      
      return null
    } catch (err) {
      error.value = err instanceof Error ? err.message : '检查价格失败'
      console.error('Failed to check price:', err)
      return null
    } finally {
      loading.value = false
    }
  }

  /**
   * 消费墨币
   */
  const consumeCoins = async (
    featureKey: string,
    extraInfo?: Record<string, any>
  ): Promise<ConsumeResult | null> => {
    try {
      loading.value = true
      error.value = null
      
      const response = await api.inkCoin.consume(featureKey, extraInfo)
      
      if (response.ok && response.data) {
        balance.value = response.data.balance
        return response.data as ConsumeResult
      }
      
      // 处理错误响应（如余额不足）
      if (!response.ok && response.error) {
        error.value = response.error
        
        // 如果响应中包含余额信息，更新余额
        if (response.data && 'balance' in response.data) {
          balance.value = response.data.balance
        }
        
        return {
          success: false,
          message: response.error,
          balance: response.data?.balance || 0,
          cost: response.data?.cost || 0,
          shortage: response.data?.shortage || 0
        }
      }
      
      return null
    } catch (err) {
      error.value = err instanceof Error ? err.message : '消费失败'
      console.error('Failed to consume coins:', err)
      return null
    } finally {
      loading.value = false
    }
  }

  /**
   * 每日签到
   */
  const dailyCheckin = async () => {
    try {
      loading.value = true
      error.value = null
      
      const response = await api.inkCoin.dailyCheckin()
      
      if (response.ok && response.data) {
        balance.value = response.data.balance
        return response.data
      }
      
      // 处理已签到的情况
      if (!response.ok && response.error) {
        error.value = response.error
        if (response.data && 'balance' in response.data) {
          balance.value = response.data.balance
        }
      }
      
      return null
    } catch (err) {
      error.value = err instanceof Error ? err.message : '签到失败'
      console.error('Failed to check in:', err)
      return null
    } finally {
      loading.value = false
    }
  }

  /**
   * 获取交易记录
   */
  const fetchTransactions = async (limit = 20, offset = 0) => {
    try {
      loading.value = true
      error.value = null
      
      const response = await api.inkCoin.getTransactions(limit, offset)
      
      if (response.ok && response.data) {
        return response.data.transactions
      }
      
      return []
    } catch (err) {
      error.value = err instanceof Error ? err.message : '获取交易记录失败'
      console.error('Failed to fetch transactions:', err)
      return []
    } finally {
      loading.value = false
    }
  }

  /**
   * 获取所有功能价格列表
   */
  const fetchPrices = async () => {
    try {
      const response = await api.inkCoin.getPrices()
      
      if (response.ok && response.data) {
        return response.data
      }
      
      return null
    } catch (err) {
      console.error('Failed to fetch prices:', err)
      return null
    }
  }

  return {
    balance,
    loading,
    error,
    fetchBalance,
    checkPrice,
    consumeCoins,
    dailyCheckin,
    fetchTransactions,
    fetchPrices
  }
}

/**
 * 带确认对话框的墨币消费 Hook
 * 自动处理价格检查、确认对话框、扣款等完整流程
 */
export function useInkCoinWithConfirm() {
  const inkCoin = useInkCoin()
  const showConfirmDialog = ref(false)
  const currentFeature = ref<FeaturePriceInfo | null>(null)

  /**
   * 请求使用功能（会弹出确认对话框）
   */
  const requestFeature = async (featureKey: string): Promise<boolean> => {
    // 1. 检查价格
    const priceInfo = await inkCoin.checkPrice(featureKey)
    
    if (!priceInfo) {
      return false
    }

    // 2. 如果是免费功能，直接返回成功
    if (priceInfo.is_free) {
      return true
    }

    // 3. 显示确认对话框
    currentFeature.value = priceInfo
    showConfirmDialog.value = true

    // 返回 Promise，等待用户确认
    return new Promise((resolve) => {
      const checkInterval = setInterval(() => {
        if (!showConfirmDialog.value) {
          clearInterval(checkInterval)
          resolve(false)
        }
      }, 100)
    })
  }

  /**
   * 确认消费
   */
  const confirmConsume = async (extraInfo?: Record<string, any>): Promise<ConsumeResult | null> => {
    if (!currentFeature.value) return null

    const result = await inkCoin.consumeCoins(currentFeature.value.feature_key, extraInfo)
    
    if (result?.success) {
      showConfirmDialog.value = false
    }

    return result
  }

  /**
   * 取消消费
   */
  const cancelConsume = () => {
    showConfirmDialog.value = false
    currentFeature.value = null
  }

  return {
    ...inkCoin,
    showConfirmDialog,
    currentFeature,
    requestFeature,
    confirmConsume,
    cancelConsume
  }
}
