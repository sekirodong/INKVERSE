/**
 * 错误处理工具函数
 * 提供统一的错误处理、错误消息映射和错误日志记录
 */

export interface ApiError {
  error?: string;
  error_code?: string;
  message?: string;
  status?: number;
}

/**
 * 错误代码到友好消息的映射
 */
const ERROR_MESSAGES: Record<string, string> = {
  // 认证错误
  LOGIN_FAILED: '邮箱或密码错误，请重试',
  SESSION_EXPIRED: '会话已过期，请重新登录',
  UNAUTHORIZED: '未授权访问，请先登录',
  FORBIDDEN: '权限不足，无法访问',
  
  // 验证错误
  CAPTCHA_INVALID: '验证码错误，请重新输入',
  CAPTCHA_EXPIRED: '验证码已过期，请刷新后重试',
  VALIDATION_FAILED: '表单验证失败，请检查输入',
  EMAIL_INVALID: '邮箱格式不正确',
  PASSWORD_TOO_SHORT: '密码长度不足，至少需要6个字符',
  PASSWORD_MISMATCH: '两次输入的密码不一致',
  
  // 注册/登录错误
  EMAIL_EXISTS: '该邮箱已被注册',
  USER_NOT_FOUND: '用户不存在',
  EMAIL_CODE_INVALID: '邮箱验证码错误或已过期',
  EMAIL_CODE_EXPIRED: '邮箱验证码已过期，请重新发送',
  
  // 网络错误
  NETWORK_ERROR: '网络连接失败，请检查网络设置',
  TIMEOUT: '请求超时，请稍后重试',
  
  // 服务器错误
  SERVER_ERROR: '服务器错误，请稍后重试',
  SERVICE_UNAVAILABLE: '服务暂时不可用，请稍后重试',
  
  // 其他错误
  UNKNOWN_ERROR: '未知错误，请稍后重试',
  RATE_LIMIT: '操作过于频繁，请稍后再试',
};

/**
 * 处理 API 错误，返回友好的错误消息
 */
export function handleApiError(error: ApiError | Error | unknown): string {
  // 处理网络错误
  if (error instanceof TypeError && error.message.includes('fetch')) {
    logError('Network Error', error);
    return ERROR_MESSAGES.NETWORK_ERROR;
  }
  
  // 处理 API 错误响应
  if (typeof error === 'object' && error !== null) {
    const apiError = error as ApiError;
    
    // 优先使用 error_code 映射
    if (apiError.error_code && ERROR_MESSAGES[apiError.error_code]) {
      logError(`API Error: ${apiError.error_code}`, apiError);
      return ERROR_MESSAGES[apiError.error_code];
    }
    
    // 使用 HTTP 状态码判断
    if (apiError.status) {
      if (apiError.status >= 500) {
        logError('Server Error', apiError);
        return ERROR_MESSAGES.SERVER_ERROR;
      }
      if (apiError.status === 401) {
        logError('Unauthorized', apiError);
        return ERROR_MESSAGES.UNAUTHORIZED;
      }
      if (apiError.status === 403) {
        logError('Forbidden', apiError);
        return ERROR_MESSAGES.FORBIDDEN;
      }
      if (apiError.status === 429) {
        logError('Rate Limit', apiError);
        return ERROR_MESSAGES.RATE_LIMIT;
      }
    }
    
    // 使用 error 或 message 字段
    if (apiError.error) {
      logError('API Error', apiError);
      return apiError.error;
    }
    if (apiError.message) {
      logError('API Error', apiError);
      return apiError.message;
    }
  }
  
  // 处理普通 Error 对象
  if (error instanceof Error) {
    logError('Error', error);
    return error.message || ERROR_MESSAGES.UNKNOWN_ERROR;
  }
  
  // 未知错误
  logError('Unknown Error', error);
  return ERROR_MESSAGES.UNKNOWN_ERROR;
}

/**
 * 获取特定错误代码的友好消息
 */
export function getErrorMessage(errorCode: string): string {
  return ERROR_MESSAGES[errorCode] || ERROR_MESSAGES.UNKNOWN_ERROR;
}

/**
 * 记录错误日志
 * 在开发环境输出到控制台，生产环境可以发送到日志服务
 */
export function logError(context: string, error: unknown): void {
  const isDev = import.meta.env.DEV;
  
  if (isDev) {
    console.error(`[${context}]`, error);
    
    // 如果是 Error 对象，输出堆栈信息
    if (error instanceof Error && error.stack) {
      console.error('Stack trace:', error.stack);
    }
  } else {
    // 生产环境：可以发送到日志服务
    // 例如：sendToLogService({ context, error, timestamp: new Date() });
    console.error(`[${context}]`, error);
  }
}

/**
 * 检查是否为网络错误
 */
export function isNetworkError(error: unknown): boolean {
  return error instanceof TypeError && error.message.includes('fetch');
}

/**
 * 检查是否为认证错误
 */
export function isAuthError(error: ApiError): boolean {
  const authErrorCodes = ['LOGIN_FAILED', 'SESSION_EXPIRED', 'UNAUTHORIZED', 'FORBIDDEN'];
  return !!error.error_code && authErrorCodes.includes(error.error_code);
}

/**
 * 检查是否为验证错误
 */
export function isValidationError(error: ApiError): boolean {
  const validationErrorCodes = [
    'CAPTCHA_INVALID',
    'CAPTCHA_EXPIRED',
    'VALIDATION_FAILED',
    'EMAIL_INVALID',
    'PASSWORD_TOO_SHORT',
    'PASSWORD_MISMATCH',
  ];
  return !!error.error_code && validationErrorCodes.includes(error.error_code);
}

/**
 * 格式化字段错误
 * 将服务器返回的字段错误转换为友好的消息
 */
export function formatFieldErrors(errors: Record<string, string[]>): Record<string, string> {
  const formatted: Record<string, string> = {};
  
  for (const [field, messages] of Object.entries(errors)) {
    // 取第一个错误消息
    formatted[field] = messages[0] || '输入无效';
  }
  
  return formatted;
}

/**
 * 创建错误对象
 */
export function createError(
  message: string,
  errorCode?: string,
  status?: number
): ApiError {
  return {
    error: message,
    error_code: errorCode,
    status,
  };
}
