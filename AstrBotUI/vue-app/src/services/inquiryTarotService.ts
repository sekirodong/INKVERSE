/**

 * 专项问答塔罗服务 (Inquiry Tarot Mode)

 * 核心逻辑：意图识别 + 牌阵匹配 + 结构化解读

 */

import { ref } from 'vue'

import { fetchTarotCards, DOMAINS, type TarotCard } from './aetheriaTarotService'

import { MOMO_PERSONA } from './momoPersona'

import api from '@/services/api'

// 牌阵类型（专项问答使用 three_card / five_card，凯尔特十字独立使用 celtic_cross）

export type SpreadType = 'three_card' | 'five_card' | 'celtic_cross'

// 牌阵模板

export interface SpreadTemplate {

    id: SpreadType

    name: string

    cardCount: number

    positions: string[]

    description: string

}

// 牌阵模板定义

export const SPREAD_TEMPLATES: Record<SpreadType, SpreadTemplate> = {

    three_card: {

        id: 'three_card',

        name: '三张牌阵',

        cardCount: 3,

        positions: ['过去', '现在', '未来'],

        description: '适用于一般性问题，揭示事态发展脉络'

    },

    five_card: {

        id: 'five_card',

        name: '五张牌阵',

        cardCount: 5,

        positions: ['起因', '发展', '转折', '结果', '建议'],

        description: '适用于复杂问题、选择类问题或与时间相关的问题'

    },

    celtic_cross: {

        id: 'celtic_cross',

        name: '凯尔特十字牌阵',

        cardCount: 10,

        positions: ['现状', '障碍', '意识', '潜意识', '过去', '未来', '自我', '环境', '希望/恐惧', '最终结果'],

        description: '最全面的牌阵，适用于复杂问题'

    }

}

// 专项问答结果

export interface InquiryReading {

    question: string

    domain: string

    spreadType: SpreadType

    cards: Array<{

        card: TarotCard

        position: string

        interpretation: string

    }>

    conclusion: string

    verdict: 'yes' | 'no' | 'maybe'

}

// 状态

export const isLoading = ref(false)

export const error = ref<string | null>(null)

/**

 * 安全随机数

 */

function secureRandom(): number {

    const array = new Uint32Array(1)

    window.crypto.getRandomValues(array)

    return array[0] / 4294967295

}

/**

 * Fisher-Yates 洗牌

 */

function fisherYatesShuffle<T>(array: T[]): T[] {

    const arr = [...array]

    let m = arr.length

    while (m) {

        const i = Math.floor(secureRandom() * m--)

            ;[arr[m], arr[i]] = [arr[i], arr[m]]

    }

    return arr

}

/**

 * 分析用户意图，匹配合适的牌阵

 */

export async function analyzeIntent(question: string): Promise<SpreadType> {

    const prompt = `分析以下问题，判断应该使用哪种塔罗牌阵：

问题："${question}"

牌阵选项：

1. three_card - 三张牌阵（适用于简单、直接的一般性问题，如"他喜欢我吗"、"这件事会顺利吗"）

2. five_card - 五张牌阵（适用于复杂问题、选择类问题、包含时间词的问题，如"下周会怎样"、"A还是B"、"未来发展如何"）

请只输出牌阵ID（three_card/five_card），不要有其他内容。`

    try {

        const response = await api.metaphysics.aiProxySync([

            { role: 'user', content: prompt }

        ], 32, 0.3)

        const content = response.data?.content?.trim().toLowerCase() || ''

        if (content.includes('five_card')) return 'five_card'

        return 'three_card'

    } catch (err) {

        console.error('意图分析失败:', err)

        // 默认使用三张牌阵

        return 'three_card'

    }

}

/**

 * 抽取指定数量的牌

 */

export async function drawCards(count: number): Promise<TarotCard[]> {

    const allCards = await fetchTarotCards()

    const shuffled = fisherYatesShuffle(allCards)

    return shuffled.slice(0, count).map(card => ({

        ...card,

        isReversed: secureRandom() < 0.5

    }))

}

/**

 * 生成结构化解读

 */

export async function generateStructuredReading(

    question: string,

    domain: string,

    spreadType: SpreadType,

    cards: TarotCard[]

): Promise<InquiryReading> {

    isLoading.value = true

    error.value = null

    const template = SPREAD_TEMPLATES[spreadType]

    const domainLabel = DOMAINS.find(d => d.id === domain)?.label || '未知领域'

    // 构建增强版牌面信息（含RWS符号学数据和元素属性）

    const cardInfo = cards.map((card, i) => {

        const orientation = card.isReversed ? '逆位' : '正位'

        const cardAny = card as any

        const elemCn: Record<string, string> = { fire: '火', water: '水', air: '风', earth: '土' }

        let info = `【${template.positions[i]}】${card.name}（${orientation}）`

        if (cardAny.element) info += ` — 元素：${elemCn[cardAny.element] || cardAny.element}`

        if (cardAny.arcana) info += ` / ${cardAny.arcana === 'major' ? '大阿尔卡纳' : cardAny.arcana === 'court' ? '宫廷牌' : '小阿尔卡纳'}`

        // RWS 符号学数据

        if (cardAny.rws_symbolism) {

            const s = cardAny.rws_symbolism

            if (s.dominant_colors?.length) info += `\n  色彩：${s.dominant_colors.join('、')}`

            if (s.key_symbols?.length) info += `\n  符号：${s.key_symbols.join('、')}`

        }

        // 逆位三态参考

        if (card.isReversed && cardAny.reversed_modes) {

            const rm = cardAny.reversed_modes

            info += `\n  逆位三态 — 阻塞：${rm.blocked || ''} / 过度：${rm.overactive || ''} / 内化：${rm.internalized || ''}`

        }

        return info

    }).join('\n\n')

    const isCelticCross = spreadType === 'celtic_cross'

    // 计算简易元素分布（前端侧）

    const elemCounts: Record<string, number> = { '火': 0, '水': 0, '风': 0, '土': 0 }

    let majorCount = 0, minorCount = 0, courtCount = 0

    cards.forEach(c => {

        const ca = c as any

        const elemMap: Record<string, string> = { fire: '火', water: '水', air: '风', earth: '土' }

        if (ca.element && elemMap[ca.element]) elemCounts[elemMap[ca.element]]++

        if (ca.arcana === 'major') majorCount++

        else if (ca.arcana === 'court') courtCount++

        else minorCount++

    })

    const elemSummary = Object.entries(elemCounts).map(([e, c]) => `${e}${c}张`).join('、')

    const arcanaSummary = `大阿尔卡纳${majorCount}张 / 小阿尔卡纳${minorCount}张 / 宫廷牌${courtCount}张`

    // 凯尔特十字位置含义

    const celticPositionDescriptions = [

        '当前所处的核心状况',

        '面临的主要障碍或挑战（横跨现状）',

        '意识层面关注的目标或期望',

        '潜意识中隐藏的真实动机',

        '影响至今的过去事件（创伤或累积智慧）',

        '即将到来的近期发展趋势',

        '自我认知和内在态度',

        '外部环境与他人的影响',

        '内心最深处的希望或潜藏恐惧',

        '综合所有能量后的最终走向'

    ]

    // 构建位置语境注释

    const positionContext = isCelticCross

        ? `\n\n位置语境定义：\n${template.positions.map((p, i) => `${p} — ${celticPositionDescriptions[i]}`).join('\n')}`

        : ''

    // 计算每张牌最低字数和总字数要求
    const perCardMin = isCelticCross ? 120 : 150
    const conclusionMin = 350
    const blessingMin = 100
    const totalMin = cards.length * perCardMin + conclusionMin + blessingMin

    const prompt = `===== \u{1F52E} \u95EE\u535C\u4FE1\u606F =====
\u95EE\u9898\uFF1A"${question}"
\u9886\u57DF\uFF1A${domainLabel}
\u724C\u9635\uFF1A${template.name}\uFF08${cards.length}\u5F20\u724C\uFF09
${positionContext}

===== \u{1F0CF} \u62BD\u724C\u7ED3\u679C\uFF08\u542BRWS\u7B26\u53F7\u5B66\u6807\u6CE8\uFF09=====
${cardInfo}
${isCelticCross ? `\n\n\u{1F4CA} \u5927/\u5C0F\u724C\u6BD4\u4F8B\uFF1A\n${arcanaSummary}\n\n\u{1F30A} \u5143\u7D20\u5206\u5E03\uFF1A\n${elemSummary}` : `\n\n\u{1F4CA} \u724C\u9762\u6784\u6210\uFF1A${arcanaSummary}\n\u{1F30A} \u5143\u7D20\u5206\u5E03\uFF1A${elemSummary}`}

===== \u{1F4DC} \u8F93\u51FA\u8981\u6C42\uFF08\u6781\u5176\u91CD\u8981\uFF0C\u4E25\u683C\u9075\u5B88\uFF09 =====

\u2757\u2757 \u91CD\u8981\uFF1A\u5168\u6587\u603B\u5B57\u6570\u4E0D\u5F97\u5C11\u4E8E ${totalMin} \u5B57\u3002\u6BCF\u5F20\u724C\u7684\u89E3\u8BFB\u4E0D\u5F97\u5C11\u4E8E ${perCardMin} \u5B57\uFF0C\u7EFC\u5408\u7ED3\u8BBA\u4E0D\u5F97\u5C11\u4E8E ${conclusionMin} \u5B57\uFF0C\u661F\u5149\u795D\u798F\u4E0D\u5F97\u5C11\u4E8E ${blessingMin} \u5B57\u3002\u4E0D\u8981\u538B\u7F29\u5185\u5BB9\uFF0C\u6BCF\u4E2A\u6A21\u5757\u90FD\u8981\u5145\u5206\u5C55\u5F00\u89E3\u8BFB\u3002

\u8BF7\u4E25\u683C\u4F7F\u7528\u4EE5\u4E0B\u56FA\u5B9A\u6A21\u7248\u8F93\u51FA\u4F60\u7684\u89E3\u7B54\uFF0C\u4E0D\u8981\u81EA\u884C\u6DFB\u52A0\u5927\u6807\u9898\uFF0C\u4E5F\u4E0D\u8981\u9057\u6F0F\u4EFB\u4F55\u6A21\u5757\uFF08\u5FC5\u987B\u5305\u542B\u6240\u6709Emoji\u7B26\u53F7\uFF09\uFF1A

**\u3010\u4F4D\u7F6E\u540D\u79F0\u3011**
\u{1F3B4} \u5361\u724C\u540D\u79F0
\u2022 \u{1F3B4} \u724C\u9762\u8C61\u5F81\uFF1A\uFF08\u81F3\u5C11\u5199 3-5 \u53E5\u8BDD\uFF0C\u6DF1\u5165\u63CF\u8FF0\u724C\u9762 RWS \u89C6\u89C9\u7B26\u53F7\u4E0E\u6838\u5FC3\u542B\u4E49\uFF0C\u542B\u9006\u4F4D\u4E09\u6001\u89E3\u8BFB\u3002\u7528\u6E29\u6696\u800C\u4E13\u4E1A\u7684\u8BED\u8A00\u63CF\u7ED8\u724C\u9762\u753B\u9762\uFF0C\u8BA9\u95EE\u535C\u8005\u4EFF\u4F5B\u770B\u5230\u4E86\u90A3\u5F20\u724C\uFF09
\u2022 \u{1F4CD} \u4F4D\u7F6E\u542B\u4E49\uFF1A\uFF08\u81F3\u5C11\u5199 2-3 \u53E5\u8BDD\uFF0C\u5C06\u724C\u610F\u4E25\u683C\u4EE3\u5165\u8BE5\u4F4D\u7F6E\u8BED\u5883\u4E2D\u89E3\u6790\uFF0C\u5E26\u5165\u95EE\u535C\u8005\u7684\u751F\u6D3B\u611F\u53D7\uFF09
\u2022 \u{1F52E} \u5177\u4F53\u6307\u5F15\uFF1A\uFF08\u81F3\u5C11\u5199 2-3 \u53E5\u8BDD\uFF0C\u6307\u51FA\u8BE5\u724C\u5728\u5F53\u524D\u751F\u6D3B\u4E2D\u5177\u4F53\u7684\u73B0\u5B9E\u6295\u5C04\uFF0C\u7528\u201C\u4F60\u53EF\u80FD\u6B63\u5728\u7ECF\u5386...\u201D\u7684\u5171\u60C5\u53E5\u5F0F\u5F15\u5165\uFF09
\u2022 \u26A1 \u80FD\u91CF\u63D0\u793A\uFF1A\uFF08\u4E00\u53E5\u6709\u6E29\u5EA6\u4E14\u6709\u529B\u91CF\u7684\u80FD\u91CF\u6D1E\u89C1\u2014\u2014\u65E2\u50CF\u670B\u53CB\u7684\u771F\u5FC3\u8BDD\uFF0C\u53C8\u50CF\u667A\u8005\u7684\u70B9\u62E8\u3002\u5373\u4F7F\u80FD\u91CF\u6709\u6311\u6218\uFF0C\u4E5F\u8981\u6307\u51FA\u8F6C\u5316\u7684\u65B9\u5411 \u2728\uFF09

\uFF08\u6709\u51E0\u5F20\u724C\u5C31\u91CD\u590D\u8F93\u51FA\u51E0\u4E2A\u4E0A\u65B9\u533A\u5757\uFF0C\u6BCF\u5F20\u724C\u90FD\u8981\u5145\u5206\u5C55\u5F00\uFF01\uFF09

\u2726 \u7EFC\u5408\u7ED3\u8BBA\uFF08\u6B64\u90E8\u5206\u4E0D\u5F97\u5C11\u4E8E${conclusionMin}\u5B57\uFF0C\u8BF7\u5145\u5206\u5C55\u5F00\u6BCF\u4E00\u9879\uFF09
\u2022 \u{1F30A} \u724C\u9635\u6574\u4F53\u80FD\u91CF\uFF1A\uFF08\u4E24\u5230\u4E09\u53E5\u8BDD\uFF0C\u6982\u8FF0\u5143\u7D20\u5206\u5E03\u3001\u5927\u5C0F\u724C\u6BD4\u4F8B\u53CA\u5143\u7D20\u751F\u514B\u5E26\u6765\u7684\u5F20\u529B\u4E0E\u5951\u673A\uFF09
\u2022 \u{1F4A1} \u6838\u5FC3\u542F\u793A\uFF1A\uFF08\u4E09\u5230\u56DB\u53E5\u8BDD\uFF0C\u7528\u6545\u4E8B\u6027\u7684\u8BED\u8A00\u4E32\u8054\u5173\u952E\u4E92\u52A8\u4E0E\u56E0\u679C\u94FE\u6761\uFF09
\u2022 \u231B \u65F6\u95F4\u8109\u7EDC\uFF1A\uFF08\u4E24\u5230\u4E09\u53E5\u8BDD\uFF0C\u68B3\u7406\u77ED\u4E2D\u957F\u671F\u8D8B\u52BF\uFF0C\u7ED9\u4E88\u79EF\u6781\u7684\u65F6\u95F4\u7EBF\u5C55\u671B\uFF09
\u2022 \u{1F9E0} \u6DF1\u5C42\u5FC3\u7406\u6D1E\u5BDF\uFF1A\uFF08\u4E24\u5230\u4E09\u53E5\u8BDD\uFF0C\u8BC6\u522B\u9690\u85CF\u6F5C\u610F\u8BC6\u4E0E\u9632\u5FA1\u673A\u5236\uFF0C\u4EE5\u6210\u957F\u7684\u53E3\u543B\u8868\u8FBE\uFF09
\u2022 \u{1F4CB} \u5177\u4F53\u884C\u52A8\u6307\u5357\uFF1A\uFF08\u63D0\u70BC\u81F3\u5C11 2-3 \u6761\u5177\u4F53\u5EFA\u8BAE\uFF0C\u7F16\u53F7\u5217\u51FA\uFF0C\u6BCF\u6761\u90FD\u8BA9\u4EBA\u89C9\u5F97\u201C\u6211\u4ECA\u5929\u5C31\u53EF\u4EE5\u5F00\u59CB\u505A\u201D\uFF09
\u2022 \u{1F31F} \u58A8\u58A8\u5BC4\u8BED\uFF1A\uFF08\u7ED3\u5408\u724C\u9635\u6838\u5FC3\u6D1E\u89C1\u7684\u771F\u8BDA\u795D\u798F\uFF0C\u4E0D\u662F\u7A7A\u6CDB\u7684\u201C\u52A0\u6CB9\u201D\uFF0C\u800C\u662F\u76F4\u51FB\u7075\u9B42\u7684\u6E29\u6696\u529B\u91CF \u{1F496}\uFF09

\u2726 \u6700\u7EC8\u5224\u65AD
\u57FA\u4E8E\u6574\u4E2A\u724C\u9635\u80FD\u91CF\uFF0C\u5BF9\u95EE\u9898\u7ED9\u51FA\u603B\u4F53\u503E\u5411\u6027\u5224\u65AD\uFF1A
YES\uFF08\u79EF\u6781\u987A\u7545\uFF09\u2705 / NO\uFF08\u9762\u4E34\u963B\u788D/\u9700\u8981\u6539\u5F26\u6613\u8F99\uFF09\u274C / MAYBE\uFF08\u53D8\u6570\u6781\u5927/\u53D6\u51B3\u4E8E\u540E\u7EED\u884C\u52A8\uFF09\u{1F504}

\u2726 \u661F\u5149\u795D\u798F \u{1F320}\uFF08\u6B64\u90E8\u5206\u4E0D\u5F97\u5C11\u4E8E${blessingMin}\u5B57\uFF09
[\u5199\u4E00\u6BB5\u6E29\u6696\u7684\u795D\u798F\uFF0C\u4EFF\u4F5B\u662F\u4E00\u4F4D\u667A\u8005\u5728\u661F\u7A7A\u4E0B\u5BF9\u4F60\u8BF4\u7684\u8BDD\u3002\u7ED3\u5408\u672C\u6B21\u724C\u9635\u4E2D\u6700\u6838\u5FC3\u7684\u4E00\u5F20\u724C\u7684\u89C6\u89C9\u610F\u8C61\uFF0C\u9001\u4E0A\u4E00\u4EFD\u4E13\u5C5E\u4E8E\u95EE\u535C\u8005\u7684\u7075\u9B42\u795D\u798F\u3002\u4EE5\u201C\u613F...\u201D\u5F00\u5934\uFF0C\u4EE5\u201C \u2014\u2014\u58A8\u58A8\u{1F419}\u2728\u201D\u7ED3\u5C3E\u3002]

\u8BED\u8A00\u98CE\u683C\uFF1A\u4E13\u4E1A\u3001\u6709\u6DF1\u5EA6\u3001\u6709\u7A7F\u900F\u529B\uFF0C\u540C\u65F6\u6E29\u6696\u771F\u8BDA \u{1F496}
\u60C5\u611F\u57FA\u8C03\uFF1A\u6E29\u6696\u800C\u4E0D\u6D6E\u534E\uFF0C\u6DF1\u523B\u800C\u4E0D\u51B0\u51B7\u3002\u4F60\u8981\u50CF\u4E00\u4F4D\u667A\u6167\u4E14\u6E29\u6696\u7684\u670B\u53CB\uFF0C\u65E2\u80FD\u770B\u7A7F\u95EE\u535C\u8005\u7684\u5904\u5883\uFF0C\u53C8\u80FD\u7528\u6709\u529B\u91CF\u7684\u8BED\u8A00\u4E3ATA\u6307\u660E\u65B9\u5411\u3002\u5373\u4F7F\u724C\u9762\u4F20\u9012\u7684\u4FE1\u606F\u662F\u4E25\u5CFB\u7684\uFF0C\u4F60\u4E5F\u8981\u786E\u4FDD\u95EE\u535C\u8005\u5728\u8BFB\u5B8C\u540E\u611F\u53D7\u5230\u7684\u662F\u201C\u88AB\u8D4B\u80FD\u201D\u800C\u975E\u201C\u88AB\u6050\u5413\u201D\u2014\u2014\u56E0\u4E3A\u6BCF\u4E00\u5F20\u724C\u90FD\u5728\u4E3A\u4F60\u7167\u4EAE\u524D\u8DEF \u{1F31F}
Emoji\u4F7F\u7528\uFF1A\u5728\u5173\u952E\u8282\u70B9\u81EA\u7136\u4F7F\u7528emoji\u589E\u52A0\u8DA3\u5473\u6027\u548C\u4EEA\u5F0F\u611F \u2728\u{1F52E}\u26A1\u{1F319}\u{1F4AB}\u{1F98B}
\u2757 \u518D\u6B21\u5F3A\u8C03\uFF1A\u4E0D\u8981\u538B\u7F29\u5185\u5BB9\uFF01\u5145\u5206\u5C55\u5F00\u6BCF\u4E00\u4E2A\u6A21\u5757\uFF0C\u8BA9\u95EE\u535C\u8005\u83B7\u5F97\u4E00\u4EFD\u5B8C\u6574\u3001\u6DF1\u5165\u3001\u6709\u4EF7\u503C\u7684\u89E3\u8BFB\u62A5\u544A\u3002
\u9075\u5B88\u4EE5\u4E0A\u6587\u672C\u683C\u5F0F\u8981\u6C42\uFF0C\u76F4\u63A5\u8F93\u51FA\u7ED3\u679C\u5185\u5BB9\uFF0C\u7981\u6B62\u8F93\u51FA\u591A\u4F59\u7684\u5F15\u5BFC\u8BCD\u6216\u4E0D\u76F8\u5173\u6807\u9898\uFF01`

    try {

        const maxTokens = isCelticCross ? 6000 : 4000

        const response = await api.metaphysics.aiProxySync([

            { role: 'system', content: MOMO_PERSONA.systemPrompt },

            { role: 'user', content: prompt }

        ], maxTokens, 0.85)

        const content = response.data?.content || ''

        // 调试日志

        console.log('AI Response:', content)

        // 解析分段解读 - 使用新的格式匹配【位置】标记

        const positionInterpretations = template.positions.map((pos, i) => {

            // 匹配 **【位置】** 或 【位置】 开头的段落，直到下一个 **【 或 ### 或 ✦

            const escapedPos = pos.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

            const regex = new RegExp(

                `\\*?\\*?【${escapedPos}】[^\\n]*\\n([\\s\\S]*?)(?=\\*?\\*?【|###|✦|---|\$)`,

                'i'

            )

            const match = content.match(regex)

            if (match && match[1]) {

                // 清理提取的内容：移除多余的标记，保留实际解读

                let interpretation = match[1]

                    .replace(/^[\s\n]*/, '')  // 移除开头空白

                    .replace(/[\s\n]*$/, '')  // 移除结尾空白

                    .replace(/\*\*/g, '')     // 移除加粗标记

                    .replace(/^- /gm, '• ')   // 将列表标记转换

                    .trim()

                return interpretation || `${cards[i].name} 出现在${pos}位置，需结合整体牌阵分析其具体能量指向。✦`

            }

            // 备用匹配：尝试匹配位置名称后的内容

            const fallbackRegex = new RegExp(`${escapedPos}[）】:：]?\\s*([\\s\\S]*?)(?=\\n\\n|\\*\\*【|###|$)`, 'i')

            const fallbackMatch = content.match(fallbackRegex)

            return fallbackMatch?.[1]?.trim() || `${cards[i].name} 出现在${pos}位置，需结合整体牌阵分析其具体能量指向。✦`

        })

        // 解析结论 - 匹配新格式"✦ 综合结论"区块

        let conclusion = ''

        // 清理函数
        const cleanText = (t: string) => t.replace(/\*\*/g, '').replace(/^\d+\.\s*/gm, '\n• ').trim()

        // 优先匹配新格式"综合结论"
        const conclusionRegex = /(?:###\s*)?(?:\u2726\s*)?综合结论[\s\S]*?\n([\s\S]*?)(?=(?:###\s*)?(?:\u2726\s*)?(?:最终判断|星光祝福)|---\s*$|$)/i
        const conclusionMatch = content.match(conclusionRegex)
        if (conclusionMatch?.[1]) {
            conclusion = cleanText(conclusionMatch[1])
        }

        // 兜底：尝试旧格式"连结与交锋"+ "叙事"
        if (!conclusion || conclusion.length < 30) {
            const connectingRegex = /(?:###\s*)?(?:\u2726\s*)?连结与交锋[\s\S]*?\n([\s\S]*?)(?=(?:###\s*)?(?:\u2726\s*)?(?:叙事|最终判断)|---\s*$|$)/i
            const connectingMatch = content.match(connectingRegex)
            const synthesisRegex = /(?:###\s*)?(?:\u2726\s*)?叙事与落地[\s\S]*?\n([\s\S]*?)(?=(?:###\s*)?(?:\u2726\s*)?最终判断|---\s*$|$)/i
            const synthesisMatch = content.match(synthesisRegex)
            const connectingText = connectingMatch?.[1] ? cleanText(connectingMatch[1]) : ''
            const synthesisText = synthesisMatch?.[1] ? cleanText(synthesisMatch[1]) : ''
            if (connectingText && synthesisText) {
                conclusion = `\u2726 连结与交锋\n${connectingText}\n\n\u2726 叙事与落地建议\n${synthesisText}`
            } else if (connectingText) {
                conclusion = connectingText
            } else if (synthesisText) {
                conclusion = synthesisText
            }
        }

        // 再兜底：尝试"全局统筹"
        if (!conclusion || conclusion.length < 30) {
            const fallbackRegex = /(?:###\s*)?(?:\u2726\s*)?全局统筹[\s\S]*?\n([\s\S]*?)(?=(?:###\s*)?(?:\u2726\s*)?(?:最终判断|逐位)|---\s*$|$)/i
            const fallbackMatch = content.match(fallbackRegex)
            if (fallbackMatch?.[1]) {
                conclusion = cleanText(fallbackMatch[1])
            }
        }

        // 提取星光祝福（追加到结论末尾）
        const blessingRegex = /(?:###\s*)?(?:\u2726\s*)?星光祝福[\s\u{1F320}]*\n([\s\S]*?)(?=(?:###\s*)?(?:\u2726\s*)?最终判断|$)/iu
        const blessingMatch = content.match(blessingRegex)
        if (blessingMatch?.[1]?.trim()) {
            const blessingText = cleanText(blessingMatch[1])
            conclusion = conclusion ? `${conclusion}\n\n\u{1F320} 星光祝福\n${blessingText}` : blessingText
        }

        if (!conclusion || conclusion.length < 30) {
            conclusion = '\u{1F52E} 牌阵的能量指向行动与转变。请结合上述逐位分析，聚焦于可控的具体行动步骤。愿星辰庇护你的每一步 \u2728 ——墨墨\u{1F419}'
        }

        // 解析最终判断

        let verdict: 'yes' | 'no' | 'maybe' = 'maybe'

        // 在最终判断部分查找关键词

        const verdictSection = content.match(/最终判断[\s\S]*$/i)?.[0] || ''

        if (/\bYES\b/i.test(verdictSection)) verdict = 'yes'

        else if (/\bNO\b/i.test(verdictSection)) verdict = 'no'

        return {

            question,

            domain,

            spreadType,

            cards: cards.map((card, i) => ({

                card,

                position: template.positions[i],

                interpretation: positionInterpretations[i]

            })),

            conclusion,

            verdict

        } as InquiryReading

    } catch (err) {

        const message = err instanceof Error ? err.message : '未知错误'

        error.value = message

        throw err

    } finally {

        isLoading.value = false

    }

}

/**

 * 完整的专项问答流程

 */

export async function performInquiryReading(

    question: string,

    domain: string,

    userSelectedCards?: TarotCard[],

    preSelectedSpreadType?: SpreadType

): Promise<InquiryReading> {

    // 1. 使用已确定的牌阵类型，或分析意图匹配牌阵

    const spreadType = preSelectedSpreadType || await analyzeIntent(question)

    const template = SPREAD_TEMPLATES[spreadType]

    // 2. 使用用户选择的全部牌（已按正确数量抽取），或自动抽取

    let cards: TarotCard[]

    if (userSelectedCards && userSelectedCards.length > 0) {

        cards = userSelectedCards

    } else {

        cards = await drawCards(template.cardCount)

    }

    // 3. 生成结构化解读

    const reading = await generateStructuredReading(question, domain, spreadType, cards)

    // 4. 自动保存历史记录（fire-and-forget，不阻塞 UI）

    try {

        api.tarotHistory.save({

            mode: 'inquiry',

            question,

            spread_type: spreadType,

            cards: reading.cards.map(c => ({

                name: c.card.name,

                isReversed: c.card.isReversed,

                position: c.position,

                interpretation: c.interpretation

            })),

            interpretation: reading.conclusion,

            verdict: reading.verdict,

        }).catch(e => console.warn('保存塔罗历史失败:', e))

    } catch { /* ignore */ }

    return reading

}
