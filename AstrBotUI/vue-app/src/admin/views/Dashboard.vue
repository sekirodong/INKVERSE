<template>
  <div class="admin-dashboard">
    <!-- Welcome Masthead -->
    <section class="song-card welcome-banner">
      <div class="welcome-left">
        <div class="welcome-meta">
          <span class="song-seal welcome-seal">司墨中台</span>
          <span class="welcome-date">{{ todayLabel }}</span>
        </div>
        <h1 class="welcome-title">欢迎回来，{{ username }}</h1>
        <p class="welcome-desc">
          墨见浮生 RBAC 用户治理与业务运营控制台，可快捷进入用户管理、角色权限、内容与审计模块。
        </p>
      </div>
      <div class="welcome-actions">
        <el-button type="primary" @click="router.push('/admin/users')">进入用户管理</el-button>
        <el-button @click="router.push('/admin/audit')">查看审计日志</el-button>
      </div>
    </section>

    <!-- Core Module Quick Cards -->
    <section class="quick-grid">
      <button
        v-for="card in visibleCards"
        :key="card.route"
        type="button"
        class="song-card song-card-interactive quick-card"
        @click="router.push(card.route)"
      >
        <div class="quick-card-top">
          <span class="quick-tag" :class="card.toneClass">{{ card.tag }}</span>
          <span class="quick-arrow">→</span>
        </div>
        <h2 class="quick-title">{{ card.title }}</h2>
        <p class="quick-desc">{{ card.desc }}</p>
      </button>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { usePermission } from '../composables/usePermission'

const router = useRouter()
const authStore = useAuthStore()
const { hasPermission } = usePermission()

const username = computed(() => authStore.user?.username || '管理员')

const todayLabel = computed(() => {
  const d = new Date()
  return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日`
})

const allCards = [
  {
    tag: '用户',
    title: '用户列表与账号治理',
    desc: '查询注册用户、管理状态、调整墨币余额与分配 RBAC 角色。',
    route: '/admin/users',
    permission: 'user:read',
    toneClass: 'tone-celadon',
  },
  {
    tag: '权限',
    title: '角色与权限矩阵',
    desc: '配置管理员角色、功能级权限点与最小权限边界。',
    route: '/admin/roles',
    permission: 'role:read',
    toneClass: 'tone-indigo',
  },
  {
    tag: '订单',
    title: '占卜与墨币订单',
    desc: '检索用户充值订单、支付回调状态与占卜数据记录。',
    route: '/admin/divination/orders',
    permission: 'divination:read',
    toneClass: 'tone-gold',
  },
  {
    tag: '审核',
    title: '桃花谭资料审核',
    desc: '审核用户灵魂档案与兴趣标签，维护社区匹配氛围。',
    route: '/admin/matching/profiles',
    permission: 'matching:read',
    toneClass: 'tone-cinnabar',
  },
  {
    tag: '审计',
    title: '系统审计日志',
    desc: '追踪敏感操作、角色变更与登录记录，满足安全合规留痕。',
    route: '/admin/audit',
    permission: 'audit:read',
    toneClass: 'tone-celadon',
  },
  {
    tag: '公告',
    title: '系统消息与公告',
    desc: '发布全站公告通知并管理前端消息中心展示。',
    route: '/admin/announcements',
    permission: null,
    toneClass: 'tone-gold',
  },
]

const visibleCards = computed(() =>
  allCards.filter((c) => !c.permission || hasPermission(c.permission))
)
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.welcome-banner {
  padding: 1.75rem 2rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 1.25rem;
}

.welcome-meta {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  margin-bottom: 0.5rem;
}

.welcome-seal {
  font-size: 11px;
  padding: 3px 8px;
}

.welcome-date {
  font-size: 12px;
  color: var(--text-muted, #757c82);
}

.welcome-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1.5rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--text-primary, #1f2326);
  margin: 0 0 0.4rem;
}

.welcome-desc {
  font-size: 0.85rem;
  color: var(--text-secondary, #4a5056);
  margin: 0;
  max-width: 600px;
  line-height: 1.65;
}

.welcome-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1rem;
}

.quick-card {
  padding: 1.35rem 1.4rem;
  text-align: left;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.quick-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.quick-tag {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 5px;
}

.tone-celadon {
  background: rgba(79, 114, 103, 0.12);
  color: #4f7267;
}

.tone-cinnabar {
  background: rgba(184, 67, 62, 0.1);
  color: #b8433e;
}

.tone-gold {
  background: rgba(181, 133, 59, 0.14);
  color: #b5853b;
}

.tone-indigo {
  background: rgba(57, 82, 102, 0.12);
  color: #395266;
}

.quick-arrow {
  color: var(--text-muted, #757c82);
  font-size: 13px;
}

.quick-title {
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary, #1f2326);
  margin: 0.25rem 0 0;
}

.quick-desc {
  font-size: 0.8rem;
  line-height: 1.65;
  color: var(--text-muted, #757c82);
  margin: 0;
}

@media (max-width: 960px) {
  .quick-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .welcome-banner {
    padding: 1.25rem;
  }
  .quick-grid {
    grid-template-columns: 1fr;
  }
}
</style>
