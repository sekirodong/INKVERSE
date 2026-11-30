// 用户交互处理

// 处理开始拖拽
function handleStart(x) {
    if (state.shufflePhase) return;
    state.isDragging = true;
    state.lastX = x;
    state.startX = x;
    state.velocity = 0;
}

// 处理拖拽移动
function handleMove(x) {
    if (!state.isDragging || state.shufflePhase) return;
    const delta = x - state.lastX;
    state.lastX = x;
    state.fanAngle += (delta * CONFIG.dragSpeed);
}

// 处理拖拽结束
function handleEnd(x) {
    state.isDragging = false;
}

// 鼠标事件
window.addEventListener('mousedown', (e) => {
    if (state.shufflePhase) return;
    // 总是记录起始位置
    state.startX = e.clientX;
    if (e.target.closest('.card') || e.clientY > window.innerHeight * 0.5) {
        handleStart(e.clientX);
    }
});

window.addEventListener('mousemove', (e) => {
    if (state.isDragging) {
        handleMove(e.clientX);
        state.velocity = (e.movementX || 0) * CONFIG.dragSpeed;
    }
});

window.addEventListener('mouseup', (e) => handleEnd(e.clientX));

// 触摸事件
window.addEventListener('touchstart', (e) => {
    if (state.shufflePhase) return;
    // 总是记录起始位置
    state.startX = e.touches[0].clientX;
    if (e.target.closest('.card') || e.touches[0].clientY > window.innerHeight * 0.5) {
        handleStart(e.touches[0].clientX);
    }
});

window.addEventListener('touchmove', (e) => {
    if (state.isDragging) {
        const touch = e.touches[0];
        const movementX = touch.clientX - state.lastX;
        handleMove(touch.clientX);
        state.velocity = movementX * CONFIG.dragSpeed;
    }
}, { passive: false });

window.addEventListener('touchend', () => handleEnd(state.lastX));

// 点击抽牌或取消选中
window.addEventListener('click', (e) => {
    if (state.shufflePhase) return;
    
    // 如果有拖拽动作，不触发点击
    if (Math.abs(e.clientX - state.startX) > CONFIG.clickThreshold) return;
    
    const cardEl = e.target.closest('.card');
    
    // 如果点击的不是卡牌，取消所有选中状态
    if (!cardEl) {
        state.cards.forEach(card => {
            if (card.isSelected) {
                card.isSelected = false;
                card.element.style.transition = 'all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1)';
            }
        });
        return;
    }
    
    const index = parseInt(cardEl.dataset.index);
    if (!isNaN(index) && state.cards[index].active) {
        const cardObj = state.cards[index];
        
        // 第一次点击：部分抽出
        if (!cardObj.isSelected) {
            toggleCardSelection(index);
        }
        // 第二次点击：完全抽出并翻牌
        else {
            drawCard(index);
        }
    }
});
