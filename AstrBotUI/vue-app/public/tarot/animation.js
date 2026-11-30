// 动画控制

// 主更新循环
function update() {
    const centerX = window.innerWidth / 2;
    const anchorY = window.innerHeight + CONFIG.fanYOffset;
    const offsetX = window.innerWidth < 768 ? 50 : 70;
    const offsetY = window.innerWidth < 768 ? 80 : 110;
    
    // 收牌阶段（不需要额外处理，CSS transition已处理）
    if (state.shufflePhase === 'collecting') {
        // 等待收牌动画完成
    }
    // 发牌动画（从上方牌堆发到扇形位置）
    else if (state.shufflePhase === 'dealing') {
        handleDealingAnimation(centerX, anchorY, offsetX, offsetY);
    }
    // 正常交互状态
    else if (!state.shufflePhase) {
        handleNormalState(centerX, anchorY, offsetX, offsetY);
    }
    
    requestAnimationFrame(update);
}

// 处理发牌动画（从上方牌堆发到扇形位置）
function handleDealingAnimation(centerX, anchorY, offsetX, offsetY) {
    state.dealCount += CONFIG.dealSpeed; // 每帧发牌数量
    
    state.cards.forEach((card, index) => {
        if (!card.active) return;
        
        // 计算目标位置（扇形位置）
        const baseAngle = card.visualIndex * (360 / 78);
        let normalizedAngle = baseAngle % 360;
        if (normalizedAngle > 180) normalizedAngle -= 360;
        if (normalizedAngle < -180) normalizedAngle += 360;
        
        const angleRad = normalizedAngle * (Math.PI / 180);
        const targetX = centerX + Math.sin(angleRad) * CONFIG.fanRadius;
        const targetY = anchorY - Math.cos(angleRad) * CONFIG.fanRadius;
        const targetRot = normalizedAngle;
        const targetZIndex = 1000 + Math.floor(normalizedAngle);
        
        if (index < state.dealCount) {
            // 已经发出的牌 - 从牌堆飞向扇形位置
            card.element.style.transition = 'all 0.5s cubic-bezier(0.34, 1.56, 0.64, 1)';
            card.element.style.transform = `
                translate3d(${targetX - offsetX}px, ${targetY - offsetY}px, 0) 
                rotateX(${CONFIG.tiltAngle}deg) 
                rotateZ(${targetRot}deg)
            `;
            card.element.style.zIndex = targetZIndex;
            card.element.style.opacity = '1';
            card.element.style.display = 'block';
        } else {
            // 还未发出的牌 - 保持在牌堆位置
            const stackOffset = index * 0.5;
            card.element.style.transition = 'none';
            card.element.style.transform = `translate3d(${CONFIG.deckX - offsetX}px, ${CONFIG.deckY - offsetY + stackOffset}px, 0) rotateX(0deg) rotateZ(0deg)`;
            card.element.style.opacity = '1';
            card.element.style.display = 'block';
            card.element.style.zIndex = 1000 + index;
        }
    });
    
    // 发牌完成
    if (state.dealCount >= 78) {
        state.dealCount = 78;
        state.shufflePhase = null;
    }
}

// 处理正常交互状态
function handleNormalState(centerX, anchorY, offsetX, offsetY) {
    if (!state.isDragging) {
        state.fanAngle += state.velocity;
        state.velocity *= CONFIG.friction;
        if (Math.abs(state.velocity) < 0.001) state.velocity = 0;
    }
    
    const totalActive = state.cards.filter(c => c.active).length;
    const baseStep = 360 / (totalActive > 0 ? totalActive : 1);
    const angleStep = baseStep;
    
    state.cards.forEach((card) => {
        if (!card.active) return;
        
        const baseAngle = state.fanAngle + (card.visualIndex * angleStep);
        let normalizedAngle = baseAngle % 360;
        if (normalizedAngle > 180) normalizedAngle -= 360;
        if (normalizedAngle < -180) normalizedAngle += 360;
        
        const angleRad = normalizedAngle * (Math.PI / 180);
        let targetX = centerX + Math.sin(angleRad) * CONFIG.fanRadius;
        let targetY = anchorY - Math.cos(angleRad) * CONFIG.fanRadius;
        const targetRot = normalizedAngle;
        const targetZIndex = 1000 + Math.floor(normalizedAngle);
        
        // 如果是选中的牌，向上抽出一部分
        if (card.isSelected) {
            targetY -= 80; // 向上抽出80px
            card.element.style.zIndex = '2500'; // 提高层级
        } else {
            card.element.style.zIndex = targetZIndex;
        }
        
        // 只显示可见范围内的卡牌（增大可见范围）
        if (Math.abs(normalizedAngle) > 140) {
            card.element.style.display = 'none';
            return;
        } else {
            card.element.style.display = 'block';
        }
        
        card.element.style.transform = `
            translate3d(${targetX - offsetX}px, ${targetY - offsetY}px, 0) 
            rotateX(${CONFIG.tiltAngle}deg) 
            rotateZ(${targetRot}deg)
        `;
    });
}

// 响应窗口大小变化
window.addEventListener('resize', () => {
    if (window.innerWidth < 768) {
        CONFIG.fanRadius = 300;
        CONFIG.fanYOffset = 300;
        CONFIG.tiltAngle = 55;
    } else {
        CONFIG.fanRadius = 550;
        CONFIG.fanYOffset = 550;
        CONFIG.tiltAngle = 60;
    }
});
