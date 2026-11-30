/**
 * 移动端应用入口
 * 专门为移动端优化的启动文件
 */
import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router/mobile'
import './style.css'
import './styles/tokens.css'

const app = createApp(App)

// 使用 Pinia 状态管理
app.use(createPinia())

// 使用移动端路由
app.use(router)

// 挂载应用
app.mount('#app')

// 禁用双击缩放（移动端优化）
let lastTouchEnd = 0
document.addEventListener('touchend', (event) => {
  const now = Date.now()
  if (now - lastTouchEnd <= 300) {
    event.preventDefault()
  }
  lastTouchEnd = now
}, false)

// 阻止默认的下拉刷新行为
document.body.addEventListener('touchmove', (event) => {
  if (event.touches.length > 1) {
    event.preventDefault()
  }
}, { passive: false })
