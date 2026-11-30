// 塔罗牌应用配置
const CONFIG = {
    cardCount: 78,
    fanRadius: 550,
    fanYOffset: 550,
    tiltAngle: 60,
    friction: 0.95,
    dragSpeed: 0.15,
    clickThreshold: 5,
    dealSpeed: 2,  // 发牌速度：每帧发几张牌
    deckX: null,   // 牌堆X位置（屏幕中心）
    deckY: null    // 牌堆Y位置（屏幕中心偏下，动态计算）
};

// 响应式调整
if (window.innerWidth < 768) {
    CONFIG.fanRadius = 300;
    CONFIG.fanYOffset = 300;
    CONFIG.tiltAngle = 55;
}

// 应用状态
let state = {
    cards: [],
    fanAngle: 0,
    velocity: 0,
    isDragging: false,
    lastX: 0,
    startX: 0,
    animating: true,
    expansion: 1,
    shufflePhase: null,  // null | 'collecting' | 'dealing'
    dealCount: 0,
    hoveredCard: null,   // 当前悬停的牌
    selectedCard: null   // 当前选中（部分抽出）的牌
};
