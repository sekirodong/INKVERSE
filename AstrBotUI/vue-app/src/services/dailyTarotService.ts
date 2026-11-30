/**
 * 每日指引塔罗服务 (Daily Tarot Mode)
 * 核心逻辑：用户ID + 日期哈希 = 固定结果
 * 首次免费，后续返回缓存结果
 */

import { ref } from 'vue'
import { fetchTarotCards, type TarotCard } from './aetheriaTarotService'
import api from '@/services/api'

// 每日解读结果接口
export interface DailyReading {
    card: TarotCard
    isReversed: boolean
    keyword: string
    message: string
    date: string
}

// 缓存（实际项目中应存储在 localStorage 或后端）
const dailyCache = new Map<string, DailyReading>()

// 状态
export const isLoading = ref(false)
export const error = ref<string | null>(null)

/**
 * 生成稳定的哈希值（用于随机种子）
 * 使用 FNV-1a 哈希算法
 */
function hashString(str: string): number {
    let hash = 2166136261 // FNV offset basis
    for (let i = 0; i < str.length; i++) {
        hash ^= str.charCodeAt(i)
        hash = Math.imul(hash, 16777619) // FNV prime
    }
    return hash >>> 0 // Convert to unsigned 32-bit
}

/**
 * 基于种子的伪随机数生成器
 * 使用 Mulberry32 算法
 */
function seededRandom(seed: number): () => number {
    return function () {
        seed |= 0
        seed = seed + 0x6D2B79F5 | 0
        let t = Math.imul(seed ^ seed >>> 15, 1 | seed)
        t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t
        return ((t ^ t >>> 14) >>> 0) / 4294967296
    }
}

/**
 * 获取今天的日期字符串
 */
export function getTodayString(): string {
    const now = new Date()
    const year = now.getFullYear()
    const month = String(now.getMonth() + 1).padStart(2, '0')
    const day = String(now.getDate()).padStart(2, '0')
    return `${year}-${month}-${day}`
}

/**
 * 生成缓存键
 */
function getCacheKey(userId: string, date: string): string {
    return `daily_${userId}_${date}`
}

/**
 * 检查今日是否已有缓存结果
 */
export function hasTodayReading(userId: string): boolean {
    const cacheKey = getCacheKey(userId, getTodayString())
    return dailyCache.has(cacheKey)
}

/**
 * 获取缓存的今日解读
 */
export function getCachedReading(userId: string): DailyReading | null {
    const cacheKey = getCacheKey(userId, getTodayString())
    return dailyCache.get(cacheKey) || null
}

/**
 * 调用 DeepSeek API 生成每日寄语
 */
async function generateDailyMessage(card: TarotCard, isReversed: boolean): Promise<{ keyword: string, message: string }> {
    const orientation = isReversed ? '逆位' : '正位'

    const prompt = `你是晨间的"墨墨"🐙，给用户一份基于塔罗的今日温暖叮嘱 ✨

今日塔罗牌：${card.name}（${orientation}）
牌义：${card.description}

请输出以下格式（严格遵守）：
关键词：[一个2-4字的今日关键词，如：突破、静守、沟通、蜕变等]
寄语：[100-150字的运势寄语。结合牌面核心 RWS 视觉符号给出今日行动建议，温暖且有力量。语气像好朋友的晨间问候——真诚、有具体内容、让人读完会心一笑。${isReversed ? '逆位牌请分析是阻塞/过度/内化哪种状态，并给出积极的转化建议。' : ''}适度使用 ✨🌟💫🦋 等emoji增加趣味性。]
今日小咒语：[一句基于今日牌面能量的积极宣言，如"我值得被温柔以待 💝"、"每一步都在靠近答案 🌟"、"我的热情是最好的燃料 🔥"。要与今日牌面的核心能量紧密相关]
今日祝福：[以"愿"开头的一句温暖祝福，30-50字，结合牌面意象送上专属祝福，以" ——墨墨🐙✨"结尾]

注意：
- 关键词要简明有力
- 寄语要温暖有穿透力，结合牌面 RWS 符号给出具体建议
- 如果是逆位，请指出阻塞/过度/内化状态，并给出针对性积极转化建议 🦋
- 直接输出内容，不要有其他说明`

    try {
        const response = await api.metaphysics.aiProxySync([
            { role: 'system', content: '你是"墨墨"🐙，一位温暖而有洞见的灵魂伙伴。每天清晨，你都会为用户点亮一盏来自塔罗的小灯 ✨ 你的风格：温暖而有穿透力，像好朋友的一封晨间短信。你结合 Rider-Waite 牌面的核心视觉符号给出建议，逆位牌使用三态模型分析（阻塞/过度/内化），但始终给出积极的转化方向。你善用emoji增加趣味性 💫🌟🦋，禁止空泛套话，鼓励真诚温暖的祝福——每一句温暖都要锚定在牌面符号上。即使遇到暗面牌，也要找到它蕴含的积极信号和成长契机。请使用中文回复。' },
            { role: 'user', content: prompt }
        ], 512, 0.8)

        const content = response.data?.content || ''

        // 解析输出
        const keywordMatch = content.match(/关键词[：:]\s*(.+?)[\n\r]/)
        const messageMatch = content.match(/寄语[：:]\s*([\s\S]+?)(?=今日小咒语|今日祝福|$)/)
        const chantMatch = content.match(/今日小咒语[：:]\s*(.+?)[\n\r]/)
        const blessingMatch = content.match(/今日祝福[：:]\s*([\s\S]+?)$/)

        // 组合寄语+小咒语+祝福为完整消息
        let fullMessage = messageMatch?.[1]?.trim() || '今日的牌面能量指向内省与行动。留意你下意识回避的那件事，它可能正是今日的突破口 ✨'
        if (chantMatch?.[1]?.trim()) {
            fullMessage += `\n\n🔮 今日小咒语：${chantMatch[1].trim()}`
        }
        if (blessingMatch?.[1]?.trim()) {
            fullMessage += `\n\n${blessingMatch[1].trim()}`
        }

        return {
            keyword: keywordMatch?.[1]?.trim() || '审视',
            message: fullMessage
        }
    } catch (err) {
        console.error('生成每日寄语失败:', err)
        return {
            keyword: '审视',
            message: '今日的核心课题是谨慎观察。在做出重要决定前，先确认你的行动是出于清晰的判断而非惯性反应 🔮\n\n愿今天的你，带着觉察与温柔前行 ——墨墨🐙✨'
        }
    }
}

/**
 * 获取每日指引（核心函数）
 * 首次调用会生成并缓存，后续返回缓存结果
 */
export async function getDailyReading(userId: string): Promise<DailyReading> {
    const today = getTodayString()
    const cacheKey = getCacheKey(userId, today)

    // 检查缓存
    const cached = dailyCache.get(cacheKey)
    if (cached) {
        return cached
    }

    isLoading.value = true
    error.value = null

    try {
        // 生成基于用户ID和日期的稳定随机种子
        const seed = hashString(`${userId}_${today}`)
        const random = seededRandom(seed)

        // 获取所有塔罗牌
        const allCards = await fetchTarotCards()

        // 使用种子随机选择一张牌
        const cardIndex = Math.floor(random() * allCards.length)
        const selectedCard = allCards[cardIndex]

        // 50% 概率逆位（也基于种子）
        const isReversed = random() < 0.5

        // 生成 AI 解读
        const { keyword, message } = await generateDailyMessage(selectedCard, isReversed)

        // 构建结果
        const reading: DailyReading = {
            card: {
                ...selectedCard,
                isReversed
            },
            isReversed,
            keyword,
            message,
            date: today
        }

        // 缓存结果
        dailyCache.set(cacheKey, reading)

        // 同时存储到 localStorage 持久化
        try {
            localStorage.setItem(cacheKey, JSON.stringify(reading))
        } catch (e) {
            console.warn('localStorage 存储失败:', e)
        }

        return reading
    } catch (err) {
        const message = err instanceof Error ? err.message : '未知错误'
        error.value = message
        throw err
    } finally {
        isLoading.value = false
    }
}

/**
 * 从 localStorage 恢复缓存
 */
export function restoreCacheFromStorage(userId: string): void {
    const today = getTodayString()
    const cacheKey = getCacheKey(userId, today)

    try {
        const stored = localStorage.getItem(cacheKey)
        if (stored) {
            const reading = JSON.parse(stored) as DailyReading
            // 验证日期匹配
            if (reading.date === today) {
                dailyCache.set(cacheKey, reading)
            }
        }
    } catch (e) {
        console.warn('恢复缓存失败:', e)
    }
}

/**
 * 清除今日缓存（用于调试）
 */
export function clearTodayCache(userId: string): void {
    const cacheKey = getCacheKey(userId, getTodayString())
    dailyCache.delete(cacheKey)
    try {
        localStorage.removeItem(cacheKey)
    } catch (e) {
        // ignore
    }
}
