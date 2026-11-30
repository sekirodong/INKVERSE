/**
 * API Service for AstrBot
 * 连接前端和后端的API服务层
 */

// API基础配置
// 使用空字符串作为基础URL，所有请求使用相对路径（/api/...）
// 由 Nginx 反向代理转发到后端容器（生产环境）
// 开发环境由 vite.config.ts 的 proxy 配置处理
const API_BASE_URL = '';

// API响应类型
export interface ApiResponse<T = any> {
  ok: boolean;
  data?: T;
  message?: string;
  error?: string;
  error_code?: string;
}

// 用户类型
export interface User {
  id: number;
  uid: string;
  email: string;
  username: string;
  is_active: boolean;
  is_verified: boolean;
  is_admin: boolean;
  created_at: string;
  last_login?: string;
}

// 登录数据类型
export interface LoginData {
  email: string;
  password: string;
  captcha_id?: string;
  captcha_code?: string;
}

// 注册数据类型
export interface RegisterData {
  email: string;
  password: string;
  username: string;
  email_code: string;
  captcha_id?: string;
  captcha_code?: string;
}

// 发送邮箱验证码数据类型
export interface SendEmailCodeData {
  email: string;
  purpose?: 'register' | 'login' | 'reset';
  captcha_id?: string;
  captcha_code?: string;
}

// 对话类型
export interface Conversation {
  id: number;
  created_at: string;
  updated_at: string;
  is_active: boolean;
  message_count: number;
  last_message?: {
    role: string;
    content: string;
    created_at: string;
  };
}

// 消息类型
export interface Message {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  created_at: string;
  token_count?: number;
}

// 墨币相关类型
export interface InkCoinAccount {
  user_id: number;
  balance: number;
  total_earned: number;
  total_spent: number;
  updated_at: string;
}

export interface InkCoinTransaction {
  id: number;
  amount: number;
  type: 'earn' | 'spend';
  reason: string;
  created_at: string;
}

export interface InkCoinTransactionsResponse {
  transactions: InkCoinTransaction[];
  pagination: {
    page: number;
    per_page: number;
    total: number;
    has_more: boolean;
  };
}

// 抽签相关类型
export interface CheckinStatus {
  can_draw: boolean;
  has_drawn_today: boolean;
  pending_coins: number;
  today_fortune?: FortuneResult;
}

export interface FortuneResult {
  title: string;
  stars: number;
  icon: string;
  coins: number;
  story: {
    text: string;
    yi: string[];
    ji: string[];
  };
  date: string;
}

export interface FortuneRecord {
  id: number;
  date: string;
  title: string;
  stars: number;
  icon: string;
  coins_earned: number;
  story: {
    text: string;
    yi: string[];
    ji: string[];
  };
  created_at: string;
}

export interface FortuneHistoryResponse {
  records: FortuneRecord[];
  pagination: {
    page: number;
    per_page: number;
    total: number;
    has_more: boolean;
  };
}

export interface ClaimResult {
  coins_earned: number;
  new_balance: number;
  message: string;
}

// MBTI相关类型
export interface MBTIQuestion {
  id: number;
  dimension: 'EI' | 'SN' | 'TF' | 'JP';
  question: string;
  option_a: string;
  option_b: string;
}

export interface MBTIDimension {
  score: number;
  percentage: number;
  tendency: string;
}

export interface MBTIDimensionAnalysis {
  dimension: string;
  percentage: number;
  level: 'extreme' | 'strong' | 'moderate' | 'balanced';
  interpretation: string;
}

export interface MBTIResult {
  id: number;
  personality_type: string;
  dimensions: {
    EI: MBTIDimension;
    SN: MBTIDimension;
    TF: MBTIDimension;
    JP: MBTIDimension;
  };
  created_at: string;
  updated_at: string;
}

export interface MBTIQuestionsResponse {
  questions: MBTIQuestion[];
  total: number;
}

export interface MBTISubmitResponse {
  result: MBTIResult;
  analysis: MBTIDimensionAnalysis[];
  description: string;
  image_url: string;
}

/**
 * 通用请求方法
 * @param endpoint API端点
 * @param options 请求选项
 * @param timeout 超时时间（毫秒），默认30秒
 */
async function request<T>(
  endpoint: string,
  options: RequestInit = {},
  timeout: number = 30000
): Promise<ApiResponse<T>> {
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultOptions: RequestInit = {
    credentials: 'include', // 重要：携带Cookie以支持会话管理
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  };

  try {
    // 创建超时控制器
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    const response = await fetch(url, {
      ...defaultOptions,
      ...options,
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    // 尝试解析JSON响应
    let data: any;
    try {
      data = await response.json();
    } catch (parseError) {
      // 如果响应不是JSON格式
      return {
        ok: false,
        error: '服务器响应格式错误',
        error_code: 'INVALID_RESPONSE',
      };
    }

    // 检查HTTP状态码
    if (!response.ok) {
      // 处理HTTP错误状态
      return {
        ok: false,
        error: data.error || data.message || `请求失败 (${response.status})`,
        error_code: data.error_code || `HTTP_${response.status}`,
        message: data.message,
      };
    }

    // 返回成功响应
    return {
      ok: true,
      data: data.data,
      message: data.message,
    };
  } catch (error) {
    console.error('API请求失败:', error);

    // 处理不同类型的错误
    if (error instanceof Error) {
      if (error.name === 'AbortError') {
        return {
          ok: false,
          error: '请求超时，请检查网络连接',
          error_code: 'TIMEOUT',
        };
      }

      if (error.message.includes('fetch')) {
        return {
          ok: false,
          error: '网络连接失败，请检查网络设置',
          error_code: 'NETWORK_ERROR',
        };
      }

      return {
        ok: false,
        error: error.message,
        error_code: 'REQUEST_ERROR',
      };
    }

    return {
      ok: false,
      error: '未知错误',
      error_code: 'UNKNOWN_ERROR',
    };
  }
}

/**
 * 认证相关API
 */
export const authApi = {
  /**
   * 获取图形验证码
   */
  async getCaptcha(): Promise<ApiResponse<{ captcha_id: string; image?: string; code?: string }>> {
    return request('/api/auth/captcha');
  },

  /**
   * 发送邮箱验证码
   */
  async sendEmailCode(data: SendEmailCodeData): Promise<ApiResponse> {
    return request('/api/auth/send-code', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * 用户注册
   */
  async register(data: RegisterData): Promise<ApiResponse<{ user: User; token: string }>> {
    return request('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * 用户登录
   */
  async login(data: LoginData): Promise<ApiResponse<{ user: User; token: string }>> {
    return request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * 邮箱验证码登录
   */
  async loginWithEmailCode(data: { email: string; email_code: string }): Promise<ApiResponse<{ user: User; token: string }>> {
    return request('/api/auth/login/email-code', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * 用户登出
   */
  async logout(): Promise<ApiResponse> {
    return request('/api/auth/logout', {
      method: 'POST',
    });
  },

  /**
   * 获取当前用户信息
   */
  async getCurrentUser(): Promise<ApiResponse<{ user: User }>> {
    return request('/api/auth/me');
  },

  /**
   * 验证会话
   */
  async verifySession(): Promise<ApiResponse<{ authenticated: boolean; user?: User }>> {
    return request('/api/auth/verify');
  },
};

/**
 * 对话相关API
 */
export const conversationApi = {
  /**
   * 获取对话列表
   */
  async getConversations(): Promise<ApiResponse<{ conversations: Conversation[] }>> {
    return request('/api/conversation/list');
  },

  /**
   * 获取对话消息
   */
  async getMessages(
    conversationId: number,
    page: number = 1,
    perPage: number = 100
  ): Promise<ApiResponse<{
    conversation: Conversation;
    messages: Message[];
    pagination?: {
      page: number;
      per_page: number;
      has_more: boolean;
      total_pages: number;
    };
  }>> {
    return request(`/api/conversation/${conversationId}/messages?page=${page}&per_page=${perPage}`);
  },

  /**
   * 继续对话（发送消息）
   */
  async continueConversation(data: {
    conversation_id: number;
    message: string;
    max_length?: number;
  }): Promise<ApiResponse<{
    result: { results: Array<{ text: string }> };
    conversation_id: number;
    message_count: number;
  }>> {
    return request('/api/conversation/continue', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },
};

/**
 * 公共API（无需认证）
 */
export const publicApi = {
  /**
   * 生成AI回复
   */
  async generate(data: {
    prompt: string;
    user_id?: string;
    sync?: boolean;
    max_length?: number;
  }): Promise<ApiResponse<{
    result?: any;
    conversation_id?: number;
    queued?: boolean;
    history?: any[];
    message?: string;
  }>> {
    return request('/api/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * 健康检查
   */
  async health(): Promise<ApiResponse> {
    return request('/health');
  },
};

/**
 * 玄学工具相关API
 */
export const metaphysicsApi = {
  /**
   * 获取签到状态
   */
  async getCheckinStatus(): Promise<ApiResponse<CheckinStatus>> {
    return request('/api/metaphysics/checkin-status');
  },

  /**
   * 抽签
   */
  async omikujiDraw(): Promise<ApiResponse<{ fortune: FortuneResult }>> {
    return request('/api/metaphysics/omikuji-draw', {
      method: 'POST',
    });
  },

  /**
   * 领取墨币
   */
  async omikujiClaim(): Promise<ApiResponse<ClaimResult>> {
    return request('/api/metaphysics/omikuji-claim', {
      method: 'POST',
    });
  },

  /**
   * 获取抽签历史
   */
  async getFortuneHistory(page: number = 1, perPage: number = 30): Promise<ApiResponse<FortuneHistoryResponse>> {
    return request(`/api/metaphysics/fortune-history?page=${page}&per_page=${perPage}`);
  },

  /**
   * 获取墨币余额
   */
  async getInkCoins(): Promise<ApiResponse<InkCoinAccount>> {
    return request('/api/metaphysics/ink-coins');
  },

  /**
   * 获取墨币交易记录
   */
  async getInkCoinTransactions(page: number = 1, perPage: number = 30): Promise<ApiResponse<InkCoinTransactionsResponse>> {
    return request(`/api/metaphysics/ink-coins/transactions?page=${page}&per_page=${perPage}`);
  },

  /**
   * 获取MBTI题目
   */
  async getMBTIQuestions(): Promise<ApiResponse<MBTIQuestionsResponse>> {
    return request('/api/metaphysics/mbti/questions');
  },

  /**
   * 提交MBTI答案
   */
  async submitMBTI(answers: Record<number, string>): Promise<ApiResponse<MBTISubmitResponse>> {
    return request('/api/metaphysics/mbti/submit', {
      method: 'POST',
      body: JSON.stringify({ answers }),
    });
  },

  /**
   * 获取MBTI结果
   */
  async getMBTIResult(): Promise<ApiResponse<MBTIResult>> {
    return request('/api/metaphysics/mbti/result');
  },

  /**
   * 八字分析
   */
  async getBazi(birthDate: string, birthTime: string): Promise<ApiResponse> {
    // TODO: 后端需要实现此接口
    return request('/api/metaphysics/bazi', {
      method: 'POST',
      body: JSON.stringify({ birth_date: birthDate, birth_time: birthTime }),
    });
  },

  /**
   * 塔罗占卜
   */
  async getTarot(question: string): Promise<ApiResponse> {
    // TODO: 后端需要实现此接口
    return request('/api/metaphysics/tarot', {
      method: 'POST',
      body: JSON.stringify({ question }),
    });
  },

  /**
   * 生命灵数
   */
  async getNineNumbers(birthDate: string): Promise<ApiResponse> {
    // TODO: 后端需要实现此接口
    return request('/api/metaphysics/nine-numbers', {
      method: 'POST',
      body: JSON.stringify({ birth_date: birthDate }),
    });
  },

  /**
   * 每日运势
   */
  async getDailyFortune(): Promise<ApiResponse> {
    // TODO: 后端需要实现此接口
    return request('/api/metaphysics/daily-fortune');
  },

  /**
   * 缘分匹配
   */
  async getMatching(userId1: string, userId2: string): Promise<ApiResponse> {
    // TODO: 后端需要实现此接口
    return request('/api/metaphysics/matching', {
      method: 'POST',
      body: JSON.stringify({ user_id_1: userId1, user_id_2: userId2 }),
    });
  },
};

// ── 桃花谭匹配 API ────────────────────────────────────────────────
export interface MatchScore {
  total: number;
  profile_score: number;
  campus_score: number;
  meta_score: number;
  detail: {
    profile: {
      archetype_a: string; archetype_b: string; archetype_score: number;
      mbti_a: string; mbti_b: string; mbti_score: number;
      bazi_score: number; nine_score: number;
    };
    campus: {
      geo: number; circle: number; social: number;
      same_school: boolean; shared_tags: string[];
    };
    metaphysics: {
      zodiac_a: string; zodiac_b: string; zodiac_score: number;
      tarot_score: number; tarot_card: string; almanac_score: number;
    };
  };
}

export interface MatchCandidate {
  user_id: number;
  username: string;
  score: MatchScore;
}

export const matchingApi = {
  getWeeklyMatches: (limit = 5) =>
    request<{ matches: MatchCandidate[]; count: number }>(
      `/api/matching/weekly?limit=${limit}`, { method: 'GET' }
    ),

  getPairScore: (otherUserId: number) =>
    request<{ matched: boolean; score?: MatchScore; reason?: string }>(
      `/api/matching/score/${otherUserId}`, { method: 'GET' }
    ),

  recordAction: (targetUserId: number, action: 'like' | 'pass') =>
    request<{ action: string; is_mutual: boolean; chat_created: boolean; match_id: number }>(
      '/api/matching/action', {
        method: 'POST',
        body: JSON.stringify({ target_user_id: targetUserId, action }),
      }
    ),
};

// ── 端对端聊天 API ────────────────────────────────────────────────
export interface PeerMessage {
  id: number;
  conversation_id: number;
  sender_id: number;
  content: string;
  msg_type: 'text' | 'emoji' | 'image' | 'system';
  is_read: boolean;
  created_at: string;
}

export interface PeerConversation {
  id: number;
  user_a_id: number;
  user_b_id: number;
  other_user_id: number;
  match_id: number | null;
  is_active: boolean;
  message_count: number;
  unread: number;
  last_message: { content: string; sender_id: number; created_at: string; msg_type: string } | null;
  other_user: { id: number; username: string; uid: string } | null;
  created_at: string;
  updated_at: string;
}

export const peerChatApi = {
  listConversations: () =>
    request<{ conversations: PeerConversation[] }>(
      '/api/chat/conversations', { method: 'GET' }
    ),

  getOrCreateConversation: (otherUserId: number) =>
    request<{ conversation: PeerConversation }>(
      `/api/chat/conversations/${otherUserId}`, { method: 'GET' }
    ),

  getMessages: (convId: number, beforeId?: number) => {
    const q = beforeId ? `?before_id=${beforeId}&per_page=30` : '?per_page=30';
    return request<{ messages: PeerMessage[]; has_more: boolean }>(
      `/api/chat/conversations/${convId}/messages${q}`, { method: 'GET' }
    );
  },

  sendMessage: (convId: number, content: string, msgType: string = 'text') =>
    request<{ message: PeerMessage }>(
      `/api/chat/conversations/${convId}/messages`, {
        method: 'POST',
        body: JSON.stringify({ content, msg_type: msgType }),
      }
    ),

  markRead: (convId: number) =>
    request<{ ok: boolean }>(
      `/api/chat/conversations/${convId}/read`, { method: 'POST' }
    ),
};

export default {
  auth: authApi,
  conversation: conversationApi,
  public: publicApi,
  metaphysics: metaphysicsApi,
  matching: matchingApi,
  peerChat: peerChatApi,
};
