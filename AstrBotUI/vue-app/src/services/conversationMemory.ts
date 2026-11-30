/**
 * 会话记忆服务 (Conversation Memory Service)
 * 管理深度对话的上下文、情感状态和长期记忆
 */

import { ref } from 'vue'
import type { TarotCard, ChatMessage } from './aetheriaTarotService'
import { matchIntent, INTENT_TRIGGERS, detectSafetyRisk, getSafetyResponse } from './momoPersona'

// 情感状态类型
export type EmotionType = 'positive' | 'negative' | 'neutral' | 'anxious' | 'confused' | 'hopeful'

// 情感状态接口
export interface EmotionState {
    type: EmotionType
    intensity: number // 1-10
    timestamp: number
}

// 会话上下文接口
export interface ConversationContext {
    sessionId: string
    startTime: number
    domain: string
    initialQuestion?: string
    cards: TarotCard[]
    messages: ChatMessage[]
    emotionHistory: EmotionState[]
    currentEmotion: EmotionState
    drawCount: number // 已抽牌次数
    maxDraws: number // 最大抽牌数
    topics: string[] // 探讨过的话题
    insights: string[] // AI 给出的洞察
}

// 会话存储
const sessions = new Map<string, ConversationContext>()
const currentSessionId = ref<string | null>(null)

// 情感关键词映射
const EMOTION_KEYWORDS: Record<EmotionType, string[]> = {
    positive: ['开心', '高兴', '期待', '希望', '兴奋', '满足', '感谢', '幸福'],
    negative: ['难过', '伤心', '失望', '痛苦', '后悔', '愤怒', '生气', '讨厌'],
    anxious: ['焦虑', '担心', '害怕', '紧张', '不安', '恐惧', '慌'],
    confused: ['迷茫', '困惑', '不知道', '纠结', '犹豫', '为什么', '搞不懂'],
    hopeful: ['期待', '希望', '相信', '可能', '会好', '转机'],
    neutral: []
}

/**
 * 生成会话ID
 */
function generateSessionId(): string {
    return `session_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 8)}`
}

/**
 * 创建新会话
 */
export function createSession(domain: string, initialQuestion?: string): ConversationContext {
    const sessionId = generateSessionId()

    const context: ConversationContext = {
        sessionId,
        startTime: Date.now(),
        domain,
        initialQuestion,
        cards: [],
        messages: [],
        emotionHistory: [],
        currentEmotion: { type: 'neutral', intensity: 5, timestamp: Date.now() },
        drawCount: 0,
        maxDraws: 7, // 最多抽7张牌
        topics: initialQuestion ? [initialQuestion] : [],
        insights: []
    }

    sessions.set(sessionId, context)
    currentSessionId.value = sessionId

    return context
}

/**
 * 获取当前会话
 */
export function getCurrentSession(): ConversationContext | null {
    if (!currentSessionId.value) return null
    return sessions.get(currentSessionId.value) || null
}

/**
 * 获取会话
 */
export function getSession(sessionId: string): ConversationContext | null {
    return sessions.get(sessionId) || null
}

/**
 * 分析用户消息的情感状态
 */
export function analyzeEmotion(message: string): EmotionState {
    const lowerMessage = message.toLowerCase()

    let detectedType: EmotionType = 'neutral'
    let maxMatches = 0

    for (const [emotion, keywords] of Object.entries(EMOTION_KEYWORDS)) {
        const matches = keywords.filter(kw => lowerMessage.includes(kw)).length
        if (matches > maxMatches) {
            maxMatches = matches
            detectedType = emotion as EmotionType
        }
    }

    // 计算强度（基于关键词密度和感叹号等）
    let intensity = 5
    if (maxMatches > 0) {
        intensity = Math.min(10, 5 + maxMatches * 2)
    }
    if (message.includes('!') || message.includes('！')) {
        intensity = Math.min(10, intensity + 1)
    }
    if (message.includes('...') || message.includes('…')) {
        intensity = Math.max(1, intensity - 1)
    }

    return {
        type: detectedType,
        intensity,
        timestamp: Date.now()
    }
}

/**
 * 更新会话情感状态
 */
export function updateEmotion(sessionId: string, emotion: EmotionState): void {
    const session = sessions.get(sessionId)
    if (!session) return

    session.emotionHistory.push(session.currentEmotion)
    session.currentEmotion = emotion
}

/**
 * 添加消息到会话
 */
export function addMessage(sessionId: string, message: ChatMessage): void {
    const session = sessions.get(sessionId)
    if (!session) return

    session.messages.push(message)

    // 如果是用户消息，分析情感
    if (message.role === 'user') {
        const emotion = analyzeEmotion(message.content)
        updateEmotion(sessionId, emotion)
    }
}

/**
 * 添加卡牌到会话
 */
export function addCard(sessionId: string, card: TarotCard): boolean {
    const session = sessions.get(sessionId)
    if (!session) return false

    if (session.drawCount >= session.maxDraws) {
        return false // 已达到最大抽牌数
    }

    session.cards.push(card)
    session.drawCount++
    return true
}

/**
 * 判断是否需要抽牌（基于意图触发）
 */
export function shouldDrawCard(message: string, session: ConversationContext): {
    shouldDraw: boolean
    reason: string
    cardType: 'advice' | 'comfort' | 'clarify' | 'random' | null
} {
    // 检查是否还能抽牌
    if (session.drawCount >= session.maxDraws) {
        return { shouldDraw: false, reason: '已达到最大抽牌数', cardType: null }
    }

    const intent = matchIntent(message)

    if (!intent) {
        // 50%随机概率抽牌（如果用户问"还有呢"之类）
        if (message.includes('还有') || message.includes('继续') || message.includes('然后呢')) {
            const shouldDraw = Math.random() < 0.5
            return {
                shouldDraw,
                reason: shouldDraw ? '用户想要更多信息' : '当前牌面已足够解答',
                cardType: shouldDraw ? 'random' : null
            }
        }
        return { shouldDraw: false, reason: '无明确意图', cardType: null }
    }

    const trigger = INTENT_TRIGGERS[intent as keyof typeof INTENT_TRIGGERS]

    switch (trigger.action) {
        case 'DRAW_ADVICE_CARD':
            return { shouldDraw: true, reason: '用户寻求建议', cardType: 'advice' }
        case 'DRAW_COMFORT_CARD':
            return { shouldDraw: true, reason: '用户需要安慰', cardType: 'comfort' }
        case 'EXPLAIN_DETAIL':
            return { shouldDraw: false, reason: '用户需要解释，不需要新牌', cardType: null }
        case 'MAYBE_DRAW_MORE':
            const shouldDraw = Math.random() < 0.5
            return {
                shouldDraw,
                reason: shouldDraw ? '补充解读' : '当前解读已充分',
                cardType: shouldDraw ? 'random' : null
            }
        default:
            return { shouldDraw: false, reason: '未知意图', cardType: null }
    }
}

/**
 * 检查安全风险并返回处理建议
 */
export function checkSafety(message: string): {
    isSafe: boolean
    response?: string
    shouldContinue: boolean
} {
    const risk = detectSafetyRisk(message)

    if (risk.level === 'severe') {
        return {
            isSafe: false,
            response: getSafetyResponse(risk.category!),
            shouldContinue: false
        }
    }

    if (risk.level === 'moderate') {
        return {
            isSafe: true,
            response: getSafetyResponse(risk.category!),
            shouldContinue: true // 可以继续，但需要引导
        }
    }

    return { isSafe: true, shouldContinue: true }
}

/**
 * 获取情感变化趋势
 */
export function getEmotionTrend(sessionId: string): 'improving' | 'declining' | 'stable' {
    const session = sessions.get(sessionId)
    if (!session || session.emotionHistory.length < 2) return 'stable'

    const recentEmotions = session.emotionHistory.slice(-3)
    const positiveTypes: EmotionType[] = ['positive', 'hopeful']
    const negativeTypes: EmotionType[] = ['negative', 'anxious']

    let trend = 0
    for (let i = 1; i < recentEmotions.length; i++) {
        const prev = recentEmotions[i - 1]
        const curr = recentEmotions[i]

        const prevScore = positiveTypes.includes(prev.type) ? 1 : negativeTypes.includes(prev.type) ? -1 : 0
        const currScore = positiveTypes.includes(curr.type) ? 1 : negativeTypes.includes(curr.type) ? -1 : 0

        trend += currScore - prevScore
    }

    if (trend > 0) return 'improving'
    if (trend < 0) return 'declining'
    return 'stable'
}

/**
 * 生成会话总结
 */
export function generateSessionSummary(sessionId: string): string {
    const session = sessions.get(sessionId)
    if (!session) return ''

    const duration = Math.round((Date.now() - session.startTime) / 60000)
    const cardNames = session.cards.map(c => c.name).join('、')
    const trend = getEmotionTrend(sessionId)

    let trendText = '情绪保持稳定'
    if (trend === 'improving') trendText = '情绪逐渐转好'
    if (trend === 'declining') trendText = '情绪有所波动'

    return `🔮 本次探索总结

⏱️ 时长：${duration}分钟
🃏 共抽取${session.cards.length}张牌：${cardNames || '无'}
💭 探讨话题：${session.topics.slice(0, 3).join('、')}
📈 ${trendText}

✨ 墨墨陪伴你完成了这次心灵探索，愿星辰指引你的道路。`
}

/**
 * 结束会话
 */
export function endSession(sessionId: string): void {
    const session = sessions.get(sessionId)
    if (!session) return

    // 可以在这里保存到 localStorage 或发送到后端
    try {
        const key = `tarot_session_${sessionId}`
        localStorage.setItem(key, JSON.stringify({
            ...session,
            endTime: Date.now()
        }))
    } catch (e) {
        console.warn('保存会话失败:', e)
    }

    if (currentSessionId.value === sessionId) {
        currentSessionId.value = null
    }
}

/**
 * 清理旧会话（保留最近10个）
 */
export function cleanupOldSessions(): void {
    const maxSessions = 10
    const sessionKeys: string[] = []

    for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i)
        if (key?.startsWith('tarot_session_')) {
            sessionKeys.push(key)
        }
    }

    if (sessionKeys.length > maxSessions) {
        // 按时间排序，删除最旧的
        sessionKeys.sort()
        const toDelete = sessionKeys.slice(0, sessionKeys.length - maxSessions)
        toDelete.forEach(key => localStorage.removeItem(key))
    }
}
