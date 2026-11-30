<template>
  <div class="header-container">
    <div class="header-left">
      <button
        type="button"
        class="mobile-menu-btn"
        aria-label="展开侧边导航"
        @click="$emit('toggle-sidebar')"
      >
        <el-icon :size="18"><Menu /></el-icon>
      </button>
      <span class="page-title">{{ pageTitle }}</span>
    </div>

    <div class="header-right">
      <button type="button" class="portal-link-btn" @click="router.push('/dashboard')">
        返回前台
      </button>

      <el-dropdown @command="handleCommand">
        <span class="user-info">
          <span class="user-avatar">{{ username.slice(0, 1) }}</span>
          <span class="user-name">{{ username }}</span>
          <el-icon><ArrowDown /></el-icon>
        </span>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">个人信息</el-dropdown-item>
            <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, Menu } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

defineEmits<{ (e: 'toggle-sidebar'): void }>()

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const username = computed(() => authStore.user?.username || '管理员')
const pageTitle = computed(() => (route.meta.title as string) || '管理台总览')

const handleCommand = async (command: string) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出管理台吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      })

      await authStore.logout()
      ElMessage.success('已退出登录')
      router.push('/admin/login')
    } catch {
      // User cancelled
    }
  } else if (command === 'profile') {
    router.push('/admin/profile')
  }
}
</script>

<style scoped>
.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  gap: 1rem;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.mobile-menu-btn {
  display: none;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  border: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.12));
  background: var(--bg-canvas, #f6f3ec);
  color: var(--text-primary, #1f2326);
  cursor: pointer;
}

.page-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1.05rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--text-primary, #1f2326);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.portal-link-btn {
  padding: 5px 12px;
  border-radius: 8px;
  border: 1px solid var(--border-hairline-strong, rgba(31, 35, 38, 0.16));
  background: var(--bg-canvas, #f6f3ec);
  color: var(--text-secondary, #4a5056);
  font-size: 12px;
  cursor: pointer;
  transition: color 0.2s ease, border-color 0.2s ease;
}

.portal-link-btn:hover {
  color: var(--brand-celadon, #4f7267);
  border-color: var(--brand-celadon, #4f7267);
}

.user-info {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 8px;
  color: var(--text-primary, #1f2326);
  transition: background-color 0.2s ease;
}

.user-info:hover {
  background-color: var(--bg-subtle, #efeae0);
}

.user-avatar {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: rgba(79, 114, 103, 0.14);
  border: 1px solid rgba(79, 114, 103, 0.3);
  color: var(--brand-celadon, #4f7267);
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 12px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.user-name {
  font-size: 13px;
  font-weight: 500;
}

@media (max-width: 768px) {
  .mobile-menu-btn {
    display: inline-flex;
  }
  .portal-link-btn {
    display: none;
  }
}
</style>
