/**
 * DeepSeek AI Service
 * Consumes the backend SSE proxy for AI-generated numerology summaries
 */

export interface NumerologyData {
    life_path_number: number
    is_master_number: boolean
    master_number: number | null
    core_title: string
    personality_highlight: string
    personality_shadow: string
    career_advice: string
    love_insight: string
    element_info: {
        element: string
        star_name: string
        disc: string
    } | null
    active_arrows: string[]
    emotional_warnings: string[]
    grid_analysis_summary: string
    // Phase 2 extensions
    pinnacle_info?: string
    karmic_debts?: string[]
    weakness_arrows?: string[]
    health_hints?: string
}

/**
 * Generate AI numerology summary via backend SSE proxy
 * @param data - The numerology personality data
 * @param onChunk - Callback for each text chunk received
 * @param onDone - Callback when stream is complete
 * @param onError - Callback for errors
 */
export async function generateNumerologySummary(
    data: NumerologyData,
    onChunk: (text: string) => void,
    onDone: () => void,
    onError: (error: string) => void
): Promise<void> {
    const token = localStorage.getItem('astryx_auth_token')

    try {
        const response = await fetch('/api/metaphysics/nine-numbers/ai-summary', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...(token ? { 'Authorization': `Bearer ${token}` } : {})
            },
            body: JSON.stringify(data),
            credentials: 'include'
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
                        // Skip malformed JSON
                    }
                }
            }
        }

        onDone()
    } catch (error) {
        onError(error instanceof Error ? error.message : 'AI 服务暂时不可用')
    }
}
