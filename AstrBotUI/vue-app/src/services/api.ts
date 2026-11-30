/**
 * API Service using native fetch
 * Provides a centralized API interface without external dependencies
 * Updated: 2025-01-23 - Fixed API paths (墨币路径已修正)
 */

const BASE_URL = '/api'  // Force use /api prefix

interface ApiResponse<T = unknown> {
    ok?: boolean
    data?: T
    error?: string
    success?: boolean
    message?: string
}

interface RequestConfig {
    method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH'
    headers?: Record<string, string>
    body?: unknown
    timeout?: number
}

class ApiService {
    private baseURL: string
    private defaultTimeout: number

    constructor(baseURL: string, timeout = 10000) {
        this.baseURL = baseURL
        this.defaultTimeout = timeout
    }

    private getHeaders(): Record<string, string> {
        const headers: Record<string, string> = {
            'Content-Type': 'application/json'
        }

        const token = localStorage.getItem('astryx_auth_token')
        if (token) {
            headers['Authorization'] = `Bearer ${token}`
        }

        return headers
    }

    private async request<T>(endpoint: string, config: RequestConfig = {}): Promise<ApiResponse<T>> {
        const { method = 'GET', headers = {}, body, timeout = this.defaultTimeout } = config

        const controller = new AbortController()
        const timeoutId = setTimeout(() => controller.abort(), timeout)

        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, {
                method,
                headers: { ...this.getHeaders(), ...headers },
                body: body ? JSON.stringify(body) : undefined,
                signal: controller.signal,
                credentials: 'include'
            })

            clearTimeout(timeoutId)

            if (response.status === 401) {
                localStorage.removeItem('astryx_auth_token')
                // 不立即跳转，让调用方自行处理（如付款页面停留）
                const err = new Error('登录已过期，请重新登录') as any
                err.response = { status: 401 }
                throw err
            }

            const data = await response.json()

            // 如果响应不是 ok，抛出错误
            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}`)
            }

            return data as ApiResponse<T>

        } catch (error) {
            clearTimeout(timeoutId)
            if (error instanceof Error && error.name === 'AbortError') {
                throw new Error('Request timeout')
            }
            throw error
        }
    }

    async get<T>(endpoint: string, config?: RequestConfig): Promise<ApiResponse<T>> {
        return this.request<T>(endpoint, { ...config, method: 'GET' })
    }

    async post<T>(endpoint: string, body?: unknown, config?: RequestConfig): Promise<ApiResponse<T>> {
        return this.request<T>(endpoint, { ...config, method: 'POST', body })
    }

    async put<T>(endpoint: string, body?: unknown, config?: RequestConfig): Promise<ApiResponse<T>> {
        return this.request<T>(endpoint, { ...config, method: 'PUT', body })
    }

    async delete<T>(endpoint: string, config?: RequestConfig): Promise<ApiResponse<T>> {
        return this.request<T>(endpoint, { ...config, method: 'DELETE' })
    }
}

const apiService = new ApiService(BASE_URL)

// Metaphysics API wrapper
const metaphysics = {
    // Ink Coins (墨币)
    getInkCoins: () => apiService.get('/metaphysics/ink-coins'),
    getInkCoinTransactions: (page = 1, perPage = 20) =>
        apiService.get(`/metaphysics/ink-coins/transactions?page=${page}&per_page=${perPage}`),

    // Check-in & Fortune
    getCheckinStatus: () => apiService.get('/metaphysics/checkin-status'),
    drawOmikuji: () => apiService.post('/metaphysics/omikuji-draw'),
    claimOmikuji: () => apiService.post('/metaphysics/omikuji-claim'),
    getFortuneHistory: (page = 1, perPage = 30) =>
        apiService.get(`/metaphysics/fortune-history?page=${page}&per_page=${perPage}`),

    // MBTI
    getMBTIQuestions: () => apiService.get('/metaphysics/mbti/questions'),
    submitMBTI: (answers: Record<string, string>) =>
        apiService.post('/metaphysics/mbti/submit', { answers }),
    getMBTIResult: () => apiService.get<{ personality_type: string; description: string }>('/metaphysics/mbti/result'),

    // Other metaphysics
    getDailyFortune: () => apiService.get('/metaphysics/daily-fortune'),
    getBazi: (birthDate: string, birthTime?: string) =>
        apiService.post('/metaphysics/bazi', { birth_date: birthDate, birth_time: birthTime }),
    getTarot: (question: string) =>
        apiService.post('/metaphysics/tarot', { question }),
    getNineNumbers: (birthDate: string) =>
        apiService.post('/metaphysics/nine-numbers', { birth_date: birthDate }),

    // Peach Blossom (桃花潭)
    savePeachBlossomProfile: (data: {
        answers?: Record<string, string>;
        profile: { location: string; height: string; education: string; job: string; bio: string };
        tags: string[]
    }) => apiService.post('/metaphysics/peach-blossom/profile', data),
    getPeachBlossomProfile: () =>
        apiService.get<{
            is_complete: boolean;
            tags: string[];
            current_stage: number;
            stage_data: Record<string, any>;
            coins_claimed: number[];
            total_stages: number;
            location?: string;
            height?: string;
            education?: string;
            job?: string;
            bio?: string;
        }>('/metaphysics/peach-blossom/profile'),
    savePeachBlossomStage: (stage: number, data: Record<string, any>) =>
        apiService.post('/metaphysics/peach-blossom/save-stage', { stage, data }),
    getPeachBlossomProgress: () =>
        apiService.get('/metaphysics/peach-blossom/progress'),
    generatePeachBlossomReading: () =>
        apiService.post('/metaphysics/peach-blossom/ai-reading', {}, { timeout: 120000 }),

    // Soul Reports (灵魂卷轴)
    getSoulReports: () => apiService.get('/metaphysics/soul-reports'),
    getSoulReport: (type: string) => apiService.get(`/metaphysics/soul-reports/${type}`),
    checkSoulReport: (type: string) => apiService.get(`/metaphysics/soul-reports/${type}/check`),
    saveSoulReport: (type: string, data: { report_data: any; ai_summary: string; badge_label: string }) =>
        apiService.post(`/metaphysics/soul-reports/${type}`, data),
    generatePeachPortrait: (data: { answers: any; tags: string[]; profile: any }) =>
        apiService.post('/metaphysics/soul-reports/peach-portrait', data),

    // AI Chat Proxy (心镜模式 - 通过后端代理)
    aiChat: (data: { message: string; history: Array<{ role: string; content: string }>; mbti_type?: string }) =>
        apiService.post('/metaphysics/ai-chat', data, { timeout: 60000 }),
    aiChatGreeting: (data: { mbti_type?: string; mbti_description?: string }) =>
        apiService.post('/metaphysics/ai-chat/greeting', data, { timeout: 30000 }),
    
    // Generic AI Proxy Sync (用于塔罗占卜等前台直接传Prompt的场景)
    aiProxySync: (messages: Array<{ role: string; content: string }>, maxTokens: number = 1024, temperature: number = 0.85) =>
        apiService.post<{ content: string }>('/metaphysics/ai-proxy-sync', { messages, max_tokens: maxTokens, temperature }, { timeout: 300000 }),
}

// Conversation API wrapper (心灵探讨对话存储)
const conversation = {
    createConversation: () =>
        apiService.post<{ conversation_id: number; created_at: string }>('/conversation/create'),
    saveMessage: (conversationId: number, role: 'user' | 'assistant', content: string) =>
        apiService.post(`/conversation/${conversationId}/messages`, { role, content }),
    getConversations: () =>
        apiService.get('/conversation/list'),
    getMessages: (conversationId: number, page = 1, perPage = 100) =>
        apiService.get(`/conversation/${conversationId}/messages?page=${page}&per_page=${perPage}`)
}

// Auth API wrapper
const auth = {
    login: (email: string, password: string) =>
        apiService.post('/auth/login', { email, password }),
    register: (email: string, username: string, password: string) =>
        apiService.post('/auth/register', { email, username, password }),
    logout: () => apiService.post('/auth/logout'),
    getCurrentUser: () => apiService.get('/auth/me'),
    verifyEmail: (token: string) =>
        apiService.post('/auth/verify-email', { token })
}

// Notification API wrapper
const notification = {
    /**
     * 获取未读通知状态（毫秒级响应）
     * @returns {has_unread: boolean, latest_id: number, user_read_id: number, unread_count: number}
     */
    getUnreadStatus: () =>
        apiService.get('/notifications/unread-status'),
    
    /**
     * 获取通知列表（分页）
     * @param page 页码（默认1）
     * @param perPage 每页数量（默认20）
     */
    getList: (page = 1, perPage = 20) =>
        apiService.get(`/notifications/list?page=${page}&per_page=${perPage}`),
    
    /**
     * 标记全部已读
     */
    markAllRead: () =>
        apiService.post('/notifications/read-all'),
    
    /**
     * 创建新公告（管理员专用）
     * @param title 公告标题
     * @param content 公告内容
     * @param priority 优先级（默认0）
     */
    createAnnouncement: (title: string, content: string, priority = 0) =>
        apiService.post('/notifications/admin/create', { title, content, priority }),
        
    /**
     * (Admin) 获取全部通告列表（包含被禁用的）
     */
    getAdminList: (page = 1, perPage = 20) => 
        apiService.get(`/notifications/admin/list?page=${page}&per_page=${perPage}`),
        
    /**
     * (Admin) 切换通告状态
     */
    updateStatus: (id: number, isActive: boolean) => 
        apiService.put(`/notifications/admin/${id}/status`, { is_active: isActive }),
        
    /**
     * (Admin) 删除通告
     */
    deleteAnnouncement: (id: number) => 
        apiService.delete(`/notifications/admin/${id}`)
}

// Ink Coin API wrapper (墨币系统)
const inkCoin = {
    /**
     * 获取墨币余额
     */
    getBalance: () => apiService.get('/ink-coins/balance'),
    
    /**
     * 获取交易记录
     */
    getTransactions: (limit = 20, offset = 0) =>
        apiService.get(`/ink-coins/transactions?limit=${limit}&offset=${offset}`),
    
    /**
     * 获取所有功能价格列表
     */
    getPrices: () => apiService.get('/ink-coins/prices'),
    
    /**
     * 检查功能价格（考虑会员折扣）
     */
    checkPrice: (featureKey: string) =>
        apiService.post('/ink-coins/check-price', { feature_key: featureKey }),
    
    /**
     * 消费墨币
     */
    consume: (featureKey: string, extraInfo?: Record<string, any>) =>
        apiService.post('/ink-coins/consume', { feature_key: featureKey, extra_info: extraInfo }),
    
    /**
     * 每日签到
     */
    dailyCheckin: () => apiService.post('/ink-coins/daily-checkin'),
}

// Payment API wrapper (支付与充值)
const payment = {
    getRechargePlans: () => apiService.get('/payment/recharge-plans'),
    createOrder: (data: { plan_key: string; payment_type?: string }) =>
        apiService.post('/payment/create-order', data),
    getOrderStatus: (orderNo: string) =>
        apiService.get(`/payment/order-status/${orderNo}`),
    getMembership: () => apiService.get('/payment/membership'),
}

// Tarot History API wrapper (塔罗历史记录)
const tarotHistory = {
    save: (data: { mode: string; question?: string; spread_type?: string; cards: any[]; interpretation?: string; verdict?: string }) =>
        apiService.post('/tarot/history', data),
    getList: (page = 1, perPage = 20, mode?: string) => {
        let url = `/tarot/history?page=${page}&per_page=${perPage}`
        if (mode && mode !== 'all') url += `&mode=${mode}`
        return apiService.get(url)
    }
}

// Matching API wrapper (桃花谭匹配)
const matching = {
    getWeeklyMatches: (limit = 5) =>
        apiService.get(`/matching/weekly?limit=${limit}`),
    recordAction: (targetUserId: number, action: 'like' | 'pass') =>
        apiService.post('/matching/action', { target_user_id: targetUserId, action }),
}

// Peer Chat API wrapper (端对端聊天)
const peerChat = {
    listConversations: () =>
        apiService.get('/chat/conversations'),
    getOrCreateConversation: (otherUserId: number) =>
        apiService.get(`/chat/conversations/${otherUserId}`),
    getMessages: (convId: number, perPage = 30, beforeId?: number) => {
        let url = `/chat/conversations/${convId}/messages?per_page=${perPage}`
        if (beforeId) url += `&before_id=${beforeId}`
        return apiService.get(url)
    },
    sendMessage: (convId: number, content: string) =>
        apiService.post(`/chat/conversations/${convId}/messages`, { content, msg_type: 'text' }),
    markRead: (convId: number) =>
        apiService.post(`/chat/conversations/${convId}/read`),
}

const api = {
    ...apiService,
    metaphysics,
    conversation,
    auth,
    notification,
    inkCoin,
    payment,
    tarotHistory,
    matching,
    peerChat,
}

export default api

