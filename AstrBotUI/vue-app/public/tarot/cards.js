// 卡牌管理

const fanContainer = document.getElementById('fan-container');
const tableArea = document.getElementById('table-area');
const shuffleBtn = document.getElementById('shuffle-btn');

// 初始化牌组
async function initDeck() {
    fanContainer.innerHTML = '';
    tableArea.innerHTML = '';
    
    let deckData = await generateDeckData();
    deckData = fisherYatesShuffle(deckData);
    
    // 计算牌堆位置（屏幕中心偏下）
    CONFIG.deckX = window.innerWidth / 2;
    CONFIG.deckY = window.innerHeight * 0.6; // 屏幕高度的60%位置（中心偏下）
    const deckOffsetX = 70;
    const deckOffsetY = 110;
    
    state.cards = deckData.map((data, index) => {
        // 为每张牌随机分配正位或逆位（使用真随机）
        const isReversed = secureRandom() < 0.5;
        
        const cardEl = createCardElement(data, index, CONFIG.deckX, CONFIG.deckY, deckOffsetX, deckOffsetY, isReversed);
        fanContainer.appendChild(cardEl);
        
        return {
            element: cardEl,
            data: data,
            active: true,
            visualIndex: index,
            isSelected: false,  // 是否被选中（部分抽出）
            isReversed: isReversed  // 是否逆位
        };
    });
    
    state.fanAngle = 0;
    state.velocity = 0;
    state.shufflePhase = 'dealing';
    state.dealCount = 0;
}

// 创建卡牌元素
function createCardElement(data, index, deckX, deckY, offsetX, offsetY, isReversed) {
    const cardEl = document.createElement('div');
    cardEl.className = 'card';
    
    // 如果是逆位，添加标记类
    if (isReversed) {
        cardEl.classList.add('reversed');
    }
    
    // 初始位置在牌堆（屏幕上方），堆叠效果
    const stackOffset = index * 0.5; // 轻微堆叠偏移
    cardEl.style.transform = `translate3d(${deckX - offsetX}px, ${deckY - offsetY + stackOffset}px, 0) rotateX(0deg) rotateZ(0deg)`;
    cardEl.style.opacity = '1';
    cardEl.style.transition = 'none';
    cardEl.style.display = 'block';
    
    const inner = document.createElement('div');
    inner.className = 'card-inner';
    
    const back = document.createElement('div');
    back.className = 'card-face card-back';
    
    const front = document.createElement('div');
    front.className = 'card-face card-front';
    
    const art = document.createElement('div');
    art.className = 'card-art';
    
    if (data.image) {
        const img = document.createElement('img');
        img.src = data.image;
        img.alt = data.name;
        art.appendChild(img);
    } else {
        const suitIcon = data.suit === 'Cups' ? '🏆' : 
                        data.suit === 'Wands' ? '🪄' : 
                        data.suit === 'Swords' ? '⚔️' : '🪙';
        art.innerText = data.type === 'Major' ? '🔮' : suitIcon;
        art.style.fontSize = '3rem';
    }
    
    const label = document.createElement('div');
    label.className = 'card-label';
    // 不显示逆位标注，仅通过图片倒置来表示
    label.innerText = data.name;
    
    front.appendChild(art);
    front.appendChild(label);
    inner.appendChild(back);
    inner.appendChild(front);
    cardEl.appendChild(inner);
    
    cardEl.dataset.index = index;
    
    return cardEl;
}

// 洗牌动画
function startShuffleSequence() {
    if (state.shufflePhase) return;
    
    // 第一阶段：收牌到中心偏下牌堆
    state.shufflePhase = 'collecting';
    
    // 收回所有已抽出的牌
    state.cards.forEach(card => {
        if (!card.active) {
            card.active = true;
            // 移除翻转状态
            card.element.classList.remove('flipped', 'active');
            // 重置样式
            card.element.style.position = '';
            card.element.style.left = '';
            card.element.style.top = '';
            // 确保牌回到扇形容器
            if (card.element.parentNode !== fanContainer) {
                fanContainer.appendChild(card.element);
            }
        }
    });
    
    // 清空桌面区域
    tableArea.innerHTML = '';
    
    // 重新分配 visualIndex（确保所有牌都参与）
    state.cards.forEach((card, index) => {
        card.visualIndex = index;
        card.isSelected = false;  // 重置选中状态
    });
    
    // 计算牌堆位置（屏幕中心偏下）
    CONFIG.deckX = window.innerWidth / 2;
    CONFIG.deckY = window.innerHeight * 0.6; // 屏幕高度的60%位置
    const deckOffsetX = 70;
    const deckOffsetY = 110;
    
    // 将所有牌移动到中心偏下牌堆位置
    state.cards.forEach((card, index) => {
        const stackOffset = index * 0.5;
        card.element.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
        card.element.style.transform = `translate3d(${CONFIG.deckX - deckOffsetX}px, ${CONFIG.deckY - deckOffsetY + stackOffset}px, 0) rotateX(0deg) rotateZ(0deg)`;
        card.element.style.opacity = '1';
        card.element.style.display = 'block';
        card.element.style.zIndex = 1000 + index;
    });
    
    // 收牌完成后，开始发牌
    setTimeout(() => {
        state.shufflePhase = 'dealing';
        state.dealCount = 0;
    }, 800);
}

// 抽牌（两阶段：先抽出到中央，再翻牌）
function drawCard(originalIndex) {
    const cardObj = state.cards[originalIndex];
    if (!cardObj.active) return;
    
    // 如果牌已经被选中（部分抽出），则完全抽出
    if (cardObj.isSelected) {
        // 完全抽出牌
        cardObj.element.classList.add('active');
        cardObj.active = false;
        cardObj.isSelected = false;
        
        // 获取当前位置
        const rect = cardObj.element.getBoundingClientRect();
        cardObj.element.style.position = 'fixed';
        cardObj.element.style.left = rect.left + 'px';
        cardObj.element.style.top = rect.top + 'px';
        cardObj.element.style.zIndex = '2000';
        
        document.body.appendChild(cardObj.element);
        cardObj.element.offsetHeight;
        
        // 第一阶段：抽出到屏幕中央（背面朝上，放大）
        const centerX = window.innerWidth / 2;
        const centerY = window.innerHeight / 2;
        const cardWidth = 140;
        const cardHeight = 220;
        
        cardObj.element.style.transition = 'all 0.6s cubic-bezier(0.34, 1.56, 0.64, 1)';
        cardObj.element.style.left = (centerX - cardWidth / 2) + 'px';
        cardObj.element.style.top = (centerY - cardHeight / 2) + 'px';
        cardObj.element.style.transform = 'scale(1.5) rotateX(0deg) rotateZ(0deg)';
        
        // 第二阶段：延迟后翻牌并移动到桌面区域
        setTimeout(() => {
            // 翻牌
            cardObj.element.classList.add('flipped');
            
            // 再延迟后移动到桌面区域
            setTimeout(() => {
                const placeholder = document.createElement('div');
                placeholder.className = 'table-slot';
                tableArea.appendChild(placeholder);
                
                const targetRect = placeholder.getBoundingClientRect();
                cardObj.element.style.transition = 'all 0.8s cubic-bezier(0.2, 0.8, 0.2, 1)';
                cardObj.element.style.left = targetRect.left + 'px';
                cardObj.element.style.top = targetRect.top + 'px';
                cardObj.element.style.transform = 'scale(1) rotateX(0deg) rotateZ(0deg)';
            }, 600);
            
        }, 400);
        
        // 更新其他牌的 visualIndex
        state.cards.forEach((c, i) => {
            if (i > originalIndex) c.visualIndex -= 1;
        });
    }
}

// 切换牌的选中状态（部分抽出/收回）
function toggleCardSelection(originalIndex) {
    const cardObj = state.cards[originalIndex];
    if (!cardObj.active) return;
    
    // 取消其他牌的选中状态
    state.cards.forEach(card => {
        if (card !== cardObj && card.isSelected) {
            card.isSelected = false;
        }
    });
    
    // 切换当前牌的选中状态
    cardObj.isSelected = !cardObj.isSelected;
    
    // 添加过渡效果
    cardObj.element.style.transition = 'all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)';
}

// 绑定洗牌按钮
shuffleBtn.addEventListener('click', startShuffleSequence);
