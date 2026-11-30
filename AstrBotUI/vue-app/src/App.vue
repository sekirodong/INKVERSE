<template>
  <div class="min-h-screen">
    <!-- 全局导航栏 - 根据路由自动显示/隐藏 -->
    <GlobalNavigation />
    
    <!-- 路由视图 -->
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>

    <!-- Toast 通知容器 -->
    <ToastContainer />
  </div>
</template>

<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useAuthStore } from './stores/auth'
import ToastContainer from './components/ToastContainer.vue'
import GlobalNavigation from './components/GlobalNavigation.vue'

const authStore = useAuthStore()

onMounted(async () => {
  // 检查会话状态 - 实现会话持久化
  if (!authStore.isAuthenticated && !authStore.loading) {
    await authStore.checkAuth()
  }
})

// 监听认证状态变化，处理会话过期
watch(() => authStore.isAuthenticated, (newValue, oldValue) => {
  if (oldValue === true && newValue === false) {
    console.log('会话已过期或失效')
    if (authStore.error) {
      console.warn('认证错误:', authStore.error)
    }
  }
})
</script>

<style scoped>
/* 页面切换动画 */
.fade-enter-active {
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.fade-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 1, 1);
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
