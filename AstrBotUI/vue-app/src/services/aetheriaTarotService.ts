/**
 * AETHERIA 塔罗占卜服务
 * 提供墨墨 (Momo) AI 对话功能
 */
import { ref } from 'vue'
import { MOMO_PERSONA, getEnergyTone } from './momoPersona'
import api from '@/services/api'

// 专注领域配置
export const DOMAINS = [
    { id: 'love', label: '情感婚恋', icon: '❤️', desc: '关系、缘分与情感连结' },
    { id: 'career', label: '事业学业', icon: '💼', desc: '职场发展、学业与成就' },
    { id: 'wealth', label: '财富投资', icon: '💰', desc: '物质丰盛与财务流动' },
    { id: 'spirit', label: '灵性成长', icon: '⚡', desc: '自我探索与内在觉醒' }
]

// 墨墨塔罗系统 Prompt (从 momoPersona 导入)
export const TAROT_SEER_PROMPT = MOMO_PERSONA.systemPrompt

// 状态管理
export const isLoading = ref(false)
export const error = ref<string | null>(null)

// 用户数据接口
export interface UserData {
    domain: string
    energyLevel: number
    energyKeyword: string
    anchor: string
}

// 塔罗牌数据接口
export interface TarotCard {
    id: number
    name: string
    description: string
    image: string
    type?: string
    suit?: string | null
    isReversed?: boolean  // 逆位状态
}

// 聊天消息接口
export interface ChatMessage {
    role: 'user' | 'assistant'
    content: string
}

/**
 * 调用 DeepSeek API (已迁移至后端代理)
 */
async function callDeepSeek(messages: Array<{ role: string; content: string }>, maxTokens: number = 2048): Promise<string> {
    const response = await api.metaphysics.aiProxySync(messages, maxTokens, 0.85)
    
    if (response.error || (!response.ok && !response.success)) {
        throw new Error(response.message || response.error || '请求失败')
    }

    return response.data?.content || '星辰的低语暂时无法传达... (请检查网络)'
}

/**
 * 获取塔罗牌数据
 */
export async function fetchTarotCards(): Promise<TarotCard[]> {
    const response = await fetch('/tarot/cards.json')
    if (!response.ok) throw new Error('Failed to fetch cards')
    return await response.json()
}

/**
 * 随机选择卡牌
 */
export function selectRandomCards(cards: TarotCard[], count: number): TarotCard[] {
    const shuffled = [...cards].sort(() => Math.random() - 0.5)
    return shuffled.slice(0, count)
}

/**
 * 生成初始塔罗解读
 */
export async function generateTarotReading(
    userData: UserData,
    selectedCards: TarotCard[]
): Promise<string> {
    isLoading.value = true
    error.value = null

    const domainLabel = DOMAINS.find(d => d.id === userData.domain)?.label || '未知'
    const tone = getEnergyTone(userData.energyLevel)

    // 构建增强版牌面信息（含RWS符号学数据）
    const buildCardDetail = (card: TarotCard, position: string) => {
        const orientation = card.isReversed ? '逆位' : '正位'
        const cardAny = card as any  // 增强数据字段
        let detail = `【${position}】${card.name}（${orientation}）`
        if (cardAny.element) {
            const elemCn: Record<string, string> = { fire: '火', water: '水', air: '风', earth: '土' }
            detail += ` — 元素：${elemCn[cardAny.element] || cardAny.element}`
        }
        if (cardAny.rws_symbolism) {
            const s = cardAny.rws_symbolism
            if (s.dominant_colors?.length) detail += `\n  色彩暗示：${s.dominant_colors.join('、')}`
            if (s.key_symbols?.length) detail += `\n  核心符号：${s.key_symbols.join('、')}`
        }
        if (card.isReversed && cardAny.reversed_modes) {
            const rm = cardAny.reversed_modes
            detail += `\n  逆位参考 — 阻塞态：${rm.blocked || ''} / 过度态：${rm.overactive || ''} / 内化态：${rm.internalized || ''}`
        }
        return detail
    }

    const card1Detail = buildCardDetail(selectedCards[0], '当前能量')
    const card2Detail = buildCardDetail(selectedCards[1], '行动指引')

    const prompt = `===== 问卜信息 =====
关注领域：${domainLabel}
现实处境：${userData.anchor}
情绪状态：${userData.energyKeyword}（能量等级 ${userData.energyLevel}/10）

===== 抽牌结果（含RWS符号学标注）=====
${card1Detail}

${card2Detail}

===== 输出要求（四步法，精简版）=====

请按以下四步结构输出，全文控制在300字以内：

## ✦ 全局统筹
（2-3句话）两张牌的元素关系和整体能量基调。

## ✦ 逐位深潜
每张牌40-60字：
- 「${selectedCards[0].name}」出现在当前能量位上，意味着…（结合RWS视觉符号和用户处境"${userData.anchor}"）
- 「${selectedCards[1].name}」出现在行动指引位上，意味着…

## ✦ 连结与交锋
（40-60字）两张牌之间的互动关系——相辅相成还是相互拉扯？逻辑冲突在哪里？

## ✦ 叙事与落地建议
（60-80字）串联因果 + 2条具体可执行的行动建议（必须是物理行动或明确的心理边界设定）

**写作要求**：
- 专业有深度，犀利但不刻薄
- 适度使用 ✦ 🔮 ⚡ 💫 等符号增加仪式感
- 禁止"保持积极""顺其自然"等空话
- 只输出解读内容，不要有其他说明`

    try {
        const response = await callDeepSeek([
            { role: 'system', content: TAROT_SEER_PROMPT },
            { role: 'user', content: prompt }
        ], 1500)  // maxTokens
        return response
    } catch (err) {
        const message = err instanceof Error ? err.message : '未知错误'
        error.value = message
        return '星辰的低语暂时无法传达...请稍后再试。'
    } finally {
        isLoading.value = false
    }
}

/**
 * 继续对话追问
 */
export async function continueConversation(
    chatHistory: ChatMessage[],
    userMessage: string,
    selectedCards: TarotCard[]
): Promise<string> {
    isLoading.value = true
    error.value = null

    const historyText = chatHistory
        .map(m => `${m.role === 'user' ? '用户' : '先知'}: ${m.content}`)
        .join('\n')

    const prompt = `对话历史：
${historyText}

用户最新消息："${userMessage}"

作为资深塔罗解读师"墨墨"，请：
1. 保持专业、深邃、具有穿透力的语气，不回避残酷的真相
2. 结合之前抽到的牌：${selectedCards.map(c => c.name).join('、')}，点明牌面原始符号蕴含的能量倾向
3. 用中文回答，不讲空泛套话，直接切中要害
4. 可适度使用✨🌙🔮⚡等神秘符号
5. 保持简洁（100字以内），给出一个具体的洞见`

    try {
        const messages = [
            { role: 'system', content: TAROT_SEER_PROMPT },
            ...chatHistory.map(m => ({ role: m.role, content: m.content })),
            { role: 'user', content: prompt }
        ]
        const response = await callDeepSeek(messages)
        return response
    } catch (err) {
        const message = err instanceof Error ? err.message : '未知错误'
        error.value = message
        return '水晶球中的影像模糊了...请重试。'
    } finally {
        isLoading.value = false
    }
}

/**
 * 获取深度启示（元素共鸣）
 */
export async function getElementalInsight(
    selectedCards: TarotCard[],
    anchor: string
): Promise<string> {
    isLoading.value = true
    error.value = null

    const prompt = `用户抽到了以下塔罗牌：
1. ${selectedCards[0].name}
2. ${selectedCards[1].name}

用户的处境：${anchor}

作为塔罗大师，请揭示这两张牌之间的"元素共鸣"或"隐藏联系"：
1. 分析两张牌的深层互动关系
2. 揭示一个用户可能忽略的"隐秘真相"
3. 以"✨ 星辰低语："开头
4. 用神秘而震撼的语言，极其精简，50字以内`

    try {
        const response = await callDeepSeek([
            { role: 'system', content: TAROT_SEER_PROMPT },
            { role: 'user', content: prompt }
        ])
        return response
    } catch (err) {
        const message = err instanceof Error ? err.message : '未知错误'
        error.value = message
        return '✨ 星辰低语：宇宙的秘密暂时被遮蔽...请稍后再试。'
    } finally {
        isLoading.value = false
    }
}

/**
 * 判断是否需要抽取补充牌（沉浸式追问模式）
 */
export async function needsAdditionalCard(
    chatHistory: ChatMessage[],
    userMessage: string,
    selectedCards: TarotCard[]
): Promise<{ needed: boolean; reason: string }> {
    const historyText = chatHistory
        .map(m => `${m.role === 'user' ? '用户' : '先知'}: ${m.content}`)
        .join('\n')

    const prompt = `对话历史：
${historyText}

用户追问："${userMessage}"

已抽的牌：${selectedCards.map(c => c.name).join('、')}

请判断：用户的追问是否需要抽取额外的"建议牌"或"指示牌"来回答？

判断依据：
- 如果追问是关于已有牌面的深层解读 → 不需要
- 如果追问涉及新的方向、新的选择、具体行动建议 → 可能需要
- 如果用户问"如果我这样做会怎样" → 需要

请只输出以下格式：
NEED: YES 或 NO
REASON: [简短理由]`

    try {
        const response = await callDeepSeek([
            { role: 'user', content: prompt }
        ])

        const needMatch = response.match(/NEED[：:]\s*(YES|NO)/i)
        const reasonMatch = response.match(/REASON[：:]\s*(.+)/i)

        return {
            needed: needMatch?.[1]?.toUpperCase() === 'YES',
            reason: reasonMatch?.[1]?.trim() || '星象指引'
        }
    } catch (err) {
        return { needed: false, reason: '无法判断' }
    }
}

/**
 * 抽取补充牌
 */
export async function drawSupportCard(): Promise<TarotCard> {
    const allCards = await fetchTarotCards()

    // 安全随机选择
    const array = new Uint32Array(1)
    window.crypto.getRandomValues(array)
    const randomIndex = array[0] % allCards.length

    const card = allCards[randomIndex]

    // 50% 概率逆位
    window.crypto.getRandomValues(array)
    const isReversed = (array[0] % 2) === 0

    return {
        ...card,
        isReversed
    }
}

/**
 * 带补牌判断的对话续接（增强版 - 使用意图触发）
 */
export async function continueConversationWithSupport(
    chatHistory: ChatMessage[],
    userMessage: string,
    selectedCards: TarotCard[],
    sessionContext?: {
        emotionType?: string
        emotionIntensity?: number
        drawCount?: number
        maxDraws?: number
    }
): Promise<{ response: string; newCard?: TarotCard; shouldDraw?: boolean; cardType?: string }> {
    isLoading.value = true
    error.value = null

    try {
        // 使用简化的意图判断（基于关键词）
        let shouldDraw = false
        let cardType = ''
        let reason = ''

        const drawCount = sessionContext?.drawCount ?? selectedCards.length
        const maxDraws = sessionContext?.maxDraws ?? 7

        // 检查是否还能抽牌
        if (drawCount < maxDraws) {
            // 意图关键词匹配
            if (/怎么办|该怎样|建议|应该|怎么做/.test(userMessage)) {
                shouldDraw = true
                cardType = 'advice'
                reason = '用户寻求建议'
            } else if (/害怕|难过|焦虑|担心|不安|痛苦/.test(userMessage)) {
                shouldDraw = true
                cardType = 'comfort'
                reason = '用户需要安慰'
            } else if (/还有呢|继续|然后呢|更多/.test(userMessage)) {
                // 50%概率抽牌
                shouldDraw = Math.random() < 0.5
                cardType = 'random'
                reason = '用户想要更多'
            }
        }

        let newCard: TarotCard | undefined
        let cardContext = ''

        if (shouldDraw) {
            newCard = await drawSupportCard()
            const orientation = newCard.isReversed ? '逆位' : '正位'
            cardContext = `

[系统提示：根据用户意图「${reason}」，抽取了${cardType === 'advice' ? '建议牌' : cardType === 'comfort' ? '安慰牌' : '补充牌'}：${newCard.name}（${orientation}）]`
        }

        const historyText = chatHistory
            .map(m => `${m.role === 'user' ? '用户' : '墨墨'}: ${m.content}`)
            .join('\n')

        // 情感语气调整
        let emotionContext = ''
        if (sessionContext?.emotionType) {
            const emotionTones: Record<string, string> = {
                positive: '用户状态积极，可以深入探讨牌面的更深层含义',
                negative: '用户正经历困难，先承认困难的真实性，再指出具体可行的出路',
                anxious: '用户感到焦虑，帮助TA从分析瘫痪中跳出来，聚焦于可控的行动',
                confused: '用户感到迷茫，用清晰的逻辑帮TA理清牌面信息的优先级',
                hopeful: '用户怀有希望，帮助TA将希望转化为具体计划',
                neutral: '保持专业、客观、有洞察力的语气'
            }
            emotionContext = emotionTones[sessionContext.emotionType] || ''
        }

        const prompt = `对话历史：
${historyText}

用户最新消息："${userMessage}"
${cardContext}

作为资深高阶塔罗解读师"墨墨"，请：
1. ${emotionContext || '保持专业、深邃、客观冷峻的语气，拒绝毒性正能量'}
2. 结合之前抽到的牌：${selectedCards.map(c => c.name).join('、')}${newCard ? `，以及新抽取的${cardType === 'advice' ? '建议牌' : cardType === 'comfort' ? '安慰牌' : '补充牌'}：${newCard.name}` : ''}
3. ${newCard ? '重点结合这两者的元素交锋（如火水相克、风土不容）给出针对性回应' : '深入挖掘已有牌面的RWS符号暗示'}
4. 绝不使用"顺其自然"、"保持积极"等空话套话
5. 必须精简扼要（50-80字以内），提供一条可落地的微小行动建议`

        const response = await callDeepSeek([
            { role: 'system', content: TAROT_SEER_PROMPT },
            { role: 'user', content: prompt }
        ])

        return { response, newCard, shouldDraw, cardType }
    } catch (err) {
        const message = err instanceof Error ? err.message : '未知错误'
        error.value = message
        return { response: '水晶球中的影像模糊了...请重试。✨' }
    } finally {
        isLoading.value = false
    }
}
