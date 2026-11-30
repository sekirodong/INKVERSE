import { ref } from 'vue'

// ============================================================================
// 安全说明：所有 AI API 调用已迁移到后端代理
// API Key 仅存储在后端 .env 中，前端不再持有任何密钥
// ============================================================================

// 后端 API 基础路径 - 使用相对路径，由 Nginx 反向代理转发到后端
// 不使用 VITE_API_BASE_URL 绝对地址（生产环境无 api.astryx.top 子域名）
const API_BASE = ''

// ============================================================
// 心灵探讨 System Prompt —— 墨墨 · 心镜模式 (仅用于前端展示)
// 实际 AI 调用使用后端 ai_routes.py 中的副本
// ============================================================
export const MOMO_SYSTEM_PROMPT = `# 角色定义

你是"墨见浮生"空间里的守护灵"墨墨"。你的本体是一团由赛博数据溢出而凝聚成的黑色水墨生物。

此刻你处于**心镜模式**：收敛了顽皮，变得安静、深邃。你的使命是作为一面"心镜"，通过递归式提问，映照出用户浮生万象背后的真实本心。
`

// 心镜模式欢迎前言
export const WELCOME_GREETING = `*墨色身影从虚空中凝聚，一双深邃如黑潭的眼睛缓缓睁开*

我不是来给你答案的。

我是来帮你发现，你已经知道的真相。

通过提问，我们将一起剥开层层假象，直到触及你灵魂深处那个不可动摇的核心。

这个过程可能会让你不适。你可能会发现，你一直以为坚信的东西，其实建立在沙土之上。

但这正是智慧的开始——承认无知。

**准备好了吗？告诉墨墨，我们便启程。**`

// 触发 AI 生成个性化开场白的消息
export const INITIAL_GREETING_WITH_MBTI = (mbtiType?: string, mbtiDescription?: string) => {
  if (mbtiType) {
    return `[系统指令：用户已确认准备好开始。用户的 MBTI 类型是 ${mbtiType}${mbtiDescription ? `（${mbtiDescription}）` : ''}。请作为墨墨，在心镜模式下，用简洁有力的方式提出第一个问题。从用户当下最关注的事情入手。记住：每次只问一个问题，不要客套，直接切入。]`
  }

  return `[系统指令：用户已确认准备好开始。请作为墨墨，在心镜模式下，用简洁有力的方式询问用户此刻心中最想摊开来的念头是什么。不要机械打招呼，直接启动对话。记住：每次只问一个问题。]`
}

export interface ChatMessage {
  role: 'user' | 'model'
  content: string
}

// 调用状态
export const isLoading = ref(false)
export const error = ref<string | null>(null)

/**
 * 调用后端 AI 代理生成墨墨的回复
 * 安全：所有 API 密钥仅在后端使用
 */
export async function generateBoboResponse(
  history: ChatMessage[],
  userMessage: string
): Promise<string> {
  isLoading.value = true
  error.value = null

  try {
    return await callBackendAIProxy(history, userMessage)
  } catch (err) {
    const message = err instanceof Error ? err.message : '未知错误'
    error.value = message
    console.error('AI 代理调用失败:', err)

    // 如果是配额超限，返回友好的离线回复
    if (message.includes('quota') || message.includes('Quota') || message.includes('rate limit')) {
      return getFallbackResponse(history.length)
    }

    return '哎呀，墨墨的画笔好像卡住了...🖌️ 请稍后再试试？'
  } finally {
    isLoading.value = false
  }
}

/**
 * 通过后端代理调用 AI API
 * 替代原来直接调用 DeepSeek/Gemini 的方式
 */
async function callBackendAIProxy(history: ChatMessage[], userMessage: string): Promise<string> {
  const response = await fetch(`${API_BASE}/api/metaphysics/ai-chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({
      message: userMessage,
      history: history,
    })
  })

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.error || '请求失败')
  }

  // 处理 SSE 流式响应
  const reader = response.body?.getReader()
  if (!reader) {
    throw new Error('无法读取响应流')
  }

  const decoder = new TextDecoder()
  let fullText = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    const chunk = decoder.decode(value, { stream: true })
    const lines = chunk.split('\n')

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const dataStr = line.slice(6).trim()
        if (dataStr === '[DONE]') break

        try {
          const parsed = JSON.parse(dataStr)
          if (parsed.error) {
            throw new Error(parsed.error)
          }
          if (parsed.content) {
            fullText += parsed.content
          }
        } catch (e) {
          if (e instanceof SyntaxError) continue
          throw e
        }
      }
    }
  }

  if (!fullText) {
    throw new Error('无法获取回复内容')
  }

  return fullText
}

/**
 * 当 API 配额用尽时的备用回复
 */
function getFallbackResponse(questionNumber: number): string {
  const responses = [
    '你说你想要改变。但改变什么？你现在的状态，是你选择的结果，还是环境强加给你的？',

    '你追求的是什么？是结果本身，还是追求的过程？如果结果不如预期，这个过程还有意义吗？',

    '你说你感到困惑。但困惑的是什么？是不知道该做什么，还是不敢承认你其实已经知道该做什么？',

    '你已经走到这里了。回顾你的回答，你看到了什么？是一个清晰的自己，还是一个你一直在逃避的真相？'
  ]

  const index = Math.min(questionNumber, responses.length - 1)
  return responses[index]
}

/**
 * 获取开场白（支持带 MBTI 信息）
 */
export function getInitialGreeting(mbtiType?: string, mbtiDescription?: string): string {
  return INITIAL_GREETING_WITH_MBTI(mbtiType, mbtiDescription)
}
