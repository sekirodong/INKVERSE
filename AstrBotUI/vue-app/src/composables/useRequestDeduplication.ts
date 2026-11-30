import { ref } from 'vue'

/**
 * 请求去重 Composable
 * 防止同一个请求在短时间内被重复发送
 */
export function useRequestDeduplication() {
  // 存储正在进行的请求
  const pendingRequests = ref<Map<string, Promise<any>>>(new Map())

  /**
   * 执行去重请求
   * @param key 请求的唯一标识符
   * @param requestFn 请求函数
   * @returns 请求结果
   */
  async function executeRequest<T>(
    key: string,
    requestFn: () => Promise<T>
  ): Promise<T> {
    // 如果该请求正在进行中，返回现有的 Promise
    if (pendingRequests.value.has(key)) {
      console.log(`请求 ${key} 正在进行中，跳过重复请求`)
      return pendingRequests.value.get(key) as Promise<T>
    }

    // 创建新的请求
    const requestPromise = requestFn()
      .finally(() => {
        // 请求完成后，从 pending 列表中移除
        pendingRequests.value.delete(key)
      })

    // 将请求添加到 pending 列表
    pendingRequests.value.set(key, requestPromise)

    return requestPromise
  }

  /**
   * 检查某个请求是否正在进行中
   * @param key 请求的唯一标识符
   * @returns 是否正在进行中
   */
  function isPending(key: string): boolean {
    return pendingRequests.value.has(key)
  }

  /**
   * 清除所有待处理的请求
   */
  function clearAll() {
    pendingRequests.value.clear()
  }

  return {
    executeRequest,
    isPending,
    clearAll
  }
}
