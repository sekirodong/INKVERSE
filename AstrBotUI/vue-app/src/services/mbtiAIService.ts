/**
 * MBTI AI 解读服务
 * 通过后端 SSE 代理调用 AI API，流式输出性格解读
 */

export interface MBTIAIRequest {
    personality_type: string
    title: string
    badge: string
    description: string
    tags: string[]
    stats: {
        E: number
        I: number
        S: number
        N: number
        T: number
        F: number
        J: number
        P: number
    }
}

/**
 * 调用 MBTI AI 解读接口（流式 SSE）
 * @param request  - MBTI 数据
 * @param onChunk  - 每收到一段文字时的回调
 * @param onDone   - 流结束时的回调
 * @param onError  - 出错时的回调
 */
export async function generateMBTIAIInterpretation(
    request: MBTIAIRequest,
    onChunk: (text: string) => void,
    onDone: () => void,
    onError: (error: string) => void
): Promise<void> {
    const token = localStorage.getItem('astryx_auth_token')

    try {
        const response = await fetch('/api/metaphysics/mbti/ai-interpretation', {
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
