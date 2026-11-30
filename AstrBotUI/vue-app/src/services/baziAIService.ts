/**
 * 八字排盘 AI 解读服务
 * 通过后端 SSE 代理调用 AI API，流式输出五维度命理解读
 */

import type { BaziResult } from './baziService'

export interface BaziAIRequest {
    nickname: string
    gender: 'yin' | 'yang'
    pillars: BaziResult['pillars']
    dayMaster: string
    dayMasterWuXing: string
    dayMasterYinYang: string
    wuXingStats: BaziResult['wuXingStats']
    daYunList: BaziResult['daYunList']
    qiYunAge: number
    taiYuan: string
    mingGong: string
    shenGong: string
    xiShen: string
    jieQi: string
    solarDate: string
    lunarDate: string
    xingZuo: string
    shengXiao: string
}

/**
 * 从 BaziResult 构建 AI 解读请求对象
 */
export function buildAIRequest(
    result: BaziResult,
    nickname: string,
    gender: 'yin' | 'yang'
): BaziAIRequest {
    return {
        nickname,
        gender,
        pillars: result.pillars,
        dayMaster: result.dayMaster,
        dayMasterWuXing: result.dayMasterWuXing,
        dayMasterYinYang: result.dayMasterYinYang,
        wuXingStats: result.wuXingStats,
        daYunList: result.daYunList,
        qiYunAge: result.qiYunAge,
        taiYuan: result.taiYuan,
        mingGong: result.mingGong,
        shenGong: result.shenGong,
        xiShen: result.xiShen,
        jieQi: result.jieQi,
        solarDate: result.solarDate,
        lunarDate: result.lunarDate,
        xingZuo: result.xingZuo,
        shengXiao: result.shengXiao,
    }
}

/**
 * 调用八字 AI 解读接口（流式 SSE）
 * @param request  - 八字数据
 * @param onChunk  - 每收到一段文字时的回调
 * @param onDone   - 流结束时的回调
 * @param onError  - 出错时的回调
 */
export async function generateBaziInterpretation(
    request: BaziAIRequest,
    onChunk: (text: string) => void,
    onDone: () => void,
    onError: (error: string) => void
): Promise<void> {
    const token = localStorage.getItem('astryx_auth_token')

    try {
        const response = await fetch('/api/metaphysics/bazi/ai-interpretation', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token ? { Authorization: `Bearer ${token}` } : {}),
            },
            body: JSON.stringify(request),
            credentials: 'include',
        })

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}))
            throw new Error(errorData.error || `HTTP ${response.status}`)
        }

        const reader = response.body?.getReader()
        if (!reader) {
            throw new Error('Stream not available')
        }

        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
            const { done, value } = await reader.read()
            if (done) break

            buffer += decoder.decode(value, { stream: true })
            const lines = buffer.split('\n')
            buffer = lines.pop() || ''

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const dataStr = line.slice(6).trim()

                    if (dataStr === '[DONE]') {
                        onDone()
                        return
                    }

                    try {
                        const parsed = JSON.parse(dataStr)
                        if (parsed.error) {
                            onError(parsed.error)
                            return
                        }
                        if (parsed.content) {
                            onChunk(parsed.content)
                        }
                    } catch {
                        // skip malformed JSON
                    }
                }
            }
        }

        onDone()
    } catch (error) {
        onError(error instanceof Error ? error.message : 'AI 服务暂时不可用')
    }
}
