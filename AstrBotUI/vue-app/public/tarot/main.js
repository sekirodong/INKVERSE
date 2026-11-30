// 主入口文件

// 初始化应用
async function initApp() {
    console.log('🎴 塔罗牌应用启动中...');
    
    // 初始化牌组
    await initDeck();
    
    // 启动动画循环
    requestAnimationFrame(update);
    
    console.log('✅ 塔罗牌应用已就绪');
}

// 页面加载完成后启动
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initApp);
} else {
    initApp();
}
