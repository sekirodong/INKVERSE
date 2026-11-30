// 发牌动画补丁 - 在index.html的update函数开头添加此代码

// 在 function update() { 之后，在现有代码之前添加：

if (state.shufflePhase === 'dealing') {
    const centerX = window.innerWidth / 2;
    const anchorY = window.innerHeight + CONFIG.fanYOffset;
    const offsetX = window.innerWidth < 768 ? 50 : 70;
    const offsetY = window.innerWidth < 768 ? 80 : 110;
    
    state.dealCount += 3; // 每帧发3张牌
    
    state.cards.forEach((card, index) => {
        if (!card.active) return;
        
        // 计算目标位置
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
            // 已经发出的牌
            card.element.style.opacity = '1';
            card.element.style.transition = 'all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1)';
            card.element.style.transform = `
                translate3d(${targetX - offsetX}px, ${targetY - offsetY}px, 0) 
                rotateX(${CONFIG.tiltAngle}deg) 
                rotateZ(${targetRot}deg)
            `;
            card.element.style.zIndex = targetZIndex;
            card.element.style.display = 'block';
        } else {
            // 还未发出的牌
            card.element.style.opacity = '0';
            card.element.style.display = 'none';
        }
    });
    
    // 发牌完成
    if (state.dealCount >= 78) {
        state.dealCount = 78;
        state.shufflePhase = null;
    }
    
    requestAnimationFrame(update);
    return; // 重要：发牌时不执行后续代码
}

// 然后继续原有的update函数代码...
