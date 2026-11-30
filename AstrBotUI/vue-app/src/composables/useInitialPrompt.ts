/**
 * 用于处理从搜索框传递的初始提示词
 * 使用示例：在 AI 对话页面自动触发第一轮对话
 */
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'

export function useInitialPrompt() {
  const route = useRoute()
  const initialPrompt = ref<string>('')
  const hasInitialPrompt = ref(false)

  onMounted(() => {
    // 从 URL Query 中获取 initialPrompt 参数
    const prompt = route.query.initialPrompt as string
    
    if (prompt && prompt.trim()) {
      initialPrompt.value = prompt.trim()
      hasInitialPrompt.value = true
    }
  })

  return {
    initialPrompt,
    hasInitialPrompt
  }
}
