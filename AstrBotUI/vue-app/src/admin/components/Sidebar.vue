<template>
  <el-menu
    :default-active="activeMenu"
    class="sidebar-menu"
    background-color="#1e2427"
    text-color="#d4cec3"
    active-text-color="#d4af6a"
    router
    @select="$emit('select')"
  >
    <div class="logo">
      <span class="logo-seal">墨</span>
      <div class="logo-text">
        <h3>墨见浮生</h3>
        <p>治理中台</p>
      </div>
    </div>

    <!-- Dashboard -->
    <el-menu-item index="/admin/dashboard">
      <el-icon><HomeFilled /></el-icon>
      <span>总览仪表盘</span>
    </el-menu-item>

    <!-- User Management -->
    <el-sub-menu
      v-if="hasAnyPermission(['user:read', 'role:read', 'permission:read'])"
      index="users"
    >
      <template #title>
        <el-icon><User /></el-icon>
        <span>用户与权限</span>
      </template>
      <el-menu-item v-if="hasPermission('user:read')" index="/admin/users">
        用户列表
      </el-menu-item>
      <el-menu-item v-if="hasPermission('role:read')" index="/admin/roles">
        角色管理
      </el-menu-item>
      <el-menu-item v-if="hasPermission('permission:read')" index="/admin/permissions">
        权限管理
      </el-menu-item>
    </el-sub-menu>

    <!-- Dictionary Management -->
    <el-menu-item v-if="hasPermission('dictionary:read')" index="/admin/dictionary">
      <el-icon><Document /></el-icon>
      <span>数据字典</span>
    </el-menu-item>

    <!-- Audit Logs -->
    <el-menu-item v-if="hasPermission('audit:read')" index="/admin/audit">
      <el-icon><List /></el-icon>
      <span>审计日志</span>
    </el-menu-item>

    <!-- System Announcements -->
    <el-menu-item index="/admin/announcements">
      <el-icon><Bell /></el-icon>
      <span>消息公告</span>
    </el-menu-item>

    <!-- Divination Management -->
    <el-sub-menu v-if="hasPermission('divination:read')" index="divination">
      <template #title>
        <el-icon><MagicStick /></el-icon>
        <span>占卜与订单</span>
      </template>
      <el-menu-item index="/admin/divination/mbti">MBTI 题库</el-menu-item>
      <el-menu-item index="/admin/divination/tarot">塔罗牌库</el-menu-item>
      <el-menu-item index="/admin/divination/bazi">八字解读</el-menu-item>
      <el-menu-item index="/admin/divination/orders">订单查询</el-menu-item>
    </el-sub-menu>

    <!-- Matching Management -->
    <el-sub-menu v-if="hasPermission('matching:read')" index="matching">
      <template #title>
        <el-icon><Connection /></el-icon>
        <span>桃花谭匹配</span>
      </template>
      <el-menu-item index="/admin/matching/profiles">资料审核</el-menu-item>
      <el-menu-item index="/admin/matching/config">算法配置</el-menu-item>
    </el-sub-menu>
  </el-menu>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  HomeFilled,
  User,
  Document,
  List,
  MagicStick,
  Connection,
  Bell,
} from '@element-plus/icons-vue'
import { usePermission } from '../composables/usePermission'

defineEmits<{ (e: 'select'): void }>()

const route = useRoute()
const { hasPermission, hasAnyPermission } = usePermission()

const activeMenu = computed(() => route.path)
</script>

<style scoped>
.sidebar-menu {
  height: 100%;
  border-right: none;
}

.logo {
  padding: 18px 16px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  margin-bottom: 6px;
}

.logo-seal {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 5px;
  border: 1.5px solid #b8433e;
  background: rgba(184, 67, 62, 0.16);
  color: #e2827e;
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 13px;
  font-weight: 600;
  flex-shrink: 0;
}

.logo-text h3 {
  margin: 0;
  font-family: var(--font-serif-ink, 'Noto Serif SC', serif);
  font-size: 15px;
  letter-spacing: 0.12em;
  color: #f6f3ec;
}

.logo-text p {
  margin: 2px 0 0;
  font-size: 11px;
  color: #9ba3a8;
  letter-spacing: 0.08em;
}
</style>
