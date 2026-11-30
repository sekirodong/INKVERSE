// ===== 配置 =====
const DOMAINS = [
    { id: 'love', label: '情感婚恋', icon: '❤️', desc: '关系、缘分与情感连结' },
    { id: 'career', label: '事业学业', icon: '💼', desc: '职场发展、学业与成就' },
    { id: 'wealth', label: '财富投资', icon: '💰', desc: '物质丰盛与财务流动' },
    { id: 'spirit', label: '灵性成长', icon: '⚡', desc: '自我探索与内在觉醒' }
];

// ===== 状态管理 =====
const state = {
    phase: 'input', // input, loading, reading
    userData: {
        domain: '',
        energyLevel: 5,
        energyKeyword: '',
        anchor: ''
    },
    selectedCards: [],
    chatHistory: [],
    isTyping: false
};

// ===== DOM 元素 =====
const elements = {
    inputPhase: document.getElementById('input-phase'),
    loadingPhase: document.getElementById('loading-phase'),
    readingPhase: document.getElementById('reading-phase'),
    domainGrid: document.getElementById('domain-grid'),
    energySlider: document.getElementById('energy-level'),
    energyDisplay: document.getElementById('energy-display'),
    energyKeyword: document.getElementById('energy-keyword'),
    anchorInput: document.getElementById('anchor-input'),
    startBtn: document.getElementById('start-btn'),
    tarotIframe: document.getElementById('tarot-iframe'),
    chatArea: document.getElementById('chat-area'),
    chatInput: document.getElementById('chat-input'),
    sendBtn: document.getElementById('send-btn'),
    insightBtn: document.getElementById('insight-btn'),
    resetBtn: document.getElementById('reset-btn')
};

// ===== 初始化 =====
function init() {
    renderDomains();
    attachEventListeners();
}

// ===== 渲染领域选择 =====
function renderDomains() {
    elements.domainGrid.innerHTML = DOMAINS.map(domain => `
        <button class="domain-btn" data-domain="${domain.id}">
            <span class="domain-icon">${domain.icon}</span>
            <span>${domain.label}</span>
        </button>
    `).join('');
}

// ===== 事件监听 =====
function attachEventListeners() {
    // 领域选择
    elements.domainGrid.addEventListener('click', (e) => {
        const btn = e.target.closest('.domain-btn');
        if (!btn) return;
        
        document.querySelectorAll('.domain-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        state.userData.domain = btn.dataset.domain;
        validateForm();
    });

    // 能量滑块
    elements.energySlider.addEventListener('input', (e) => {
        state.userData.energyLevel = parseInt(e.target.value);
        elements.energyDisplay.textContent = state.userData.energyLevel;
    });

    // 能量关键词
    elements.energyKeyword.addEventListener('input', (e) => {
        state.userData.energyKeyword = e.target.value;
        validateForm();
    });

    // 现实锚点
    elements.anchorInput.addEventListener('input', (e) => {
        state.userData.anchor = e.target.value;
        validateForm();
    });

    // 开始按钮
    elements.startBtn.addEventListener('click', startReading);

    // 聊天输入
    elements.chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !state.isTyping) {
            sendMessage();
        }
    });

    elements.sendBtn.addEventListener('click', sendMessage);

    // 深度启示
    elements.insightBtn.addEventListener('click', getElementalInsight);

    // 重新开始
    elements.resetBtn.addEventListener('click', reset);
}

// ===== 表单验证 =====
function validateForm() {
    const isValid = state.userData.domain && 
                   state.userData.energyKeyword.trim() && 
                   state.userData.anchor.trim();
    elements.startBtn.disabled = !isValid;
}

// ===== 开始占卜 =====
async function startReading() {
    switchPhase('loading');
    
    // 模拟洗牌动画
    await sleep(2500);
    
    // 获取塔罗牌数据
    try {
        const cards = await fetchTarotCards();
        state.selectedCards = selectRandomCards(cards, 2);
        
        switchPhase('reading');
        
        // 生成初始解读
        await generateInitialReading();
    } catch (error) {
        console.error('Error:', error);
        alert('连接失败，请重试');
        reset();
    }
}

// ===== 获取塔罗牌数据 =====
async function fetchTarotCards() {
    const response = await fetch('/cards');
    if (!response.ok) throw new Error('Failed to fetch cards');
    return await response.json();
}

// ===== 随机选择卡牌 =====
function selectRandomCards(cards, count) {
    const shuffled = [...cards].sort(() => Math.random() - 0.5);
    return shuffled.slice(0, count);
}

// ===== 生成初始解读 =====
async function generateInitialReading() {
    state.isTyping = true;
    addTypingIndicator();
    
    const domainLabel = DOMAINS.find(d => d.id === state.userData.domain)?.label || '未知';
    
    const prompt = `你是一位神秘的塔罗占卜师，名为"虚空先知"。请用诗意、深邃的中文为用户进行塔罗解读。

用户信息：
- 关注领域：${domainLabel}
- 当前能量等级：${state.userData.energyLevel}/10
- 情绪关键词：${state.userData.energyKeyword}
- 现实处境：${state.userData.anchor}

抽到的塔罗牌：
1. ${state.selectedCards[0].name} - ${state.selectedCards[0].description}
2. ${state.selectedCards[1].name} - ${state.selectedCards[1].description}

请根据以上信息：
1. 综合解读这两张牌对用户当前处境的意义
2. 根据能量等级调整语气（>7：激昂有力；<4：温柔抚慰；其他：神秘平衡）
3. 直接针对用户的具体情况给出指引
4. 保持在150字以内，语言优美而深刻
5. 只输出解读内容，不要有其他说明`;

    try {
        const response = await callDeepSeek(prompt);
        removeTypingIndicator();
        addMessage('ai', response);
        
        // 启用聊天输入
        elements.chatInput.disabled = false;
        elements.sendBtn.disabled = false;
        elements.insightBtn.disabled = false;
    } catch (error) {
        removeTypingIndicator();
        addMessage('ai', '星辰的低语暂时无法传达...请稍后再试。');
        
        // 即使失败也启用输入
        elements.chatInput.disabled = false;
        elements.sendBtn.disabled = false;
        elements.insightBtn.disabled = false;
    }
    
    state.isTyping = false;
}

// ===== 发送消息 =====
async function sendMessage() {
    const text = elements.chatInput.value.trim();
    if (!text || state.isTyping) return;
    
    addMessage('user', text);
    elements.chatInput.value = '';
    elements.chatInput.disabled = true;
    elements.sendBtn.disabled = true;
    
    state.isTyping = true;
    addTypingIndicator();
    
    const historyText = state.chatHistory
        .map(m => `${m.role === 'user' ? '用户' : '先知'}: ${m.content}`)
        .join('\n');
    
    const prompt = `对话历史：
${historyText}

用户最新消息："${text}"

作为神秘的塔罗占卜师"虚空先知"，请：
1. 保持神秘而富有洞察力的语气
2. 结合之前抽到的牌：${state.selectedCards.map(c => c.name).join('、')}
3. 用中文回答，略带诗意但不失实用性
4. 保持简洁（100字以内）`;

    try {
        const response = await callDeepSeek(prompt);
        removeTypingIndicator();
        addMessage('ai', response);
    } catch (error) {
        removeTypingIndicator();
        addMessage('ai', '水晶球中的影像模糊了...请重试。');
    }
    
    state.isTyping = false;
    elements.chatInput.disabled = false;
    elements.sendBtn.disabled = false;
    elements.chatInput.focus();
}

// ===== 深度启示 =====
async function getElementalInsight() {
    if (state.isTyping) return;
    
    state.isTyping = true;
    addTypingIndicator();
    
    const prompt = `用户抽到了以下塔罗牌：
1. ${state.selectedCards[0].name}
2. ${state.selectedCards[1].name}

用户的处境：${state.userData.anchor}

作为塔罗大师，请揭示这两张牌之间的"元素共鸣"或"隐藏联系"：
1. 分析两张牌的深层互动关系
2. 揭示一个用户可能忽略的"隐秘真相"
3. 以"✨ 星辰低语："开头
4. 用神秘而震撼的语言，100字以内`;

    try {
        const response = await callDeepSeek(prompt);
        removeTypingIndicator();
        addMessage('ai', response);
    } catch (error) {
        removeTypingIndicator();
        addMessage('ai', '✨ 星辰低语：宇宙的秘密暂时被遮蔽...请稍后再试。');
    }
    
    state.isTyping = false;
}

// ===== 调用 DeepSeek API =====
async function callDeepSeek(prompt) {
    const response = await fetch('/api/deepseek', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ prompt })
    });
    
    if (!response.ok) {
        throw new Error('DeepSeek API call failed');
    }
    
    const data = await response.json();
    return data.response;
}

// ===== 聊天消息管理 =====
function addMessage(role, content) {
    state.chatHistory.push({ role, content });
    
    const messageEl = document.createElement('div');
    messageEl.className = `chat-message ${role}-message`;
    messageEl.textContent = content;
    messageEl.style.opacity = '0';
    messageEl.style.transform = role === 'user' ? 'translateX(20px)' : 'translateX(-20px)';
    
    elements.chatArea.appendChild(messageEl);
    
    // 动画
    setTimeout(() => {
        messageEl.style.transition = 'all 0.3s ease';
        messageEl.style.opacity = '1';
        messageEl.style.transform = 'translateX(0)';
    }, 10);
    
    scrollChatToBottom();
}

function addTypingIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'typing-indicator';
    indicator.id = 'typing-indicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';
    elements.chatArea.appendChild(indicator);
    scrollChatToBottom();
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

function scrollChatToBottom() {
    elements.chatArea.scrollTop = elements.chatArea.scrollHeight;
}

// ===== 阶段切换 =====
function switchPhase(phase) {
    state.phase = phase;
    
    elements.inputPhase.classList.toggle('hidden', phase !== 'input');
    elements.loadingPhase.classList.toggle('hidden', phase !== 'loading');
    elements.readingPhase.classList.toggle('hidden', phase !== 'reading');
}

// ===== 重置 =====
function reset() {
    state.phase = 'input';
    state.userData = {
        domain: '',
        energyLevel: 5,
        energyKeyword: '',
        anchor: ''
    };
    state.selectedCards = [];
    state.chatHistory = [];
    state.isTyping = false;
    
    elements.energySlider.value = 5;
    elements.energyDisplay.textContent = 5;
    elements.energyKeyword.value = '';
    elements.anchorInput.value = '';
    elements.chatArea.innerHTML = '';
    elements.chatInput.value = '';
    
    // 重新加载 iframe
    if (elements.tarotIframe) {
        elements.tarotIframe.src = elements.tarotIframe.src;
    }
    
    document.querySelectorAll('.domain-btn').forEach(b => b.classList.remove('active'));
    
    switchPhase('input');
    validateForm();
}

// ===== 工具函数 =====
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

// ===== 启动应用 =====
init();
