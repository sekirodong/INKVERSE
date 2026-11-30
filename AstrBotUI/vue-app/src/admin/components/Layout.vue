<template>
  <el-container class="admin-layout">
    <!-- Desktop Sidebar -->
    <el-aside width="224px" class="admin-aside hidden-mobile">
      <Sidebar />
    </el-aside>

    <!-- Mobile Drawer Sidebar -->
    <el-drawer
      v-model="mobileMenuOpen"
      direction="ltr"
      :with-header="false"
      size="232px"
      class="admin-mobile-drawer"
    >
      <Sidebar @select="mobileMenuOpen = false" />
    </el-drawer>

    <el-container class="admin-body">
      <el-header class="admin-header" height="60px">
        <Header @toggle-sidebar="mobileMenuOpen = !mobileMenuOpen" />
      </el-header>
      <el-main class="admin-main song-canvas">
        <div class="admin-main-inner">
          <router-view />
        </div>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Sidebar from './Sidebar.vue'
import Header from './Header.vue'

const mobileMenuOpen = ref(false)
</script>

<style scoped>
.admin-layout {
  height: 100vh;
  overflow: hidden;
}

.admin-aside {
  background-color: #1e2427;
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  overflow-y: auto;
}

.admin-body {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.admin-header {
  background-color: var(--bg-surface, #fcfbf8);
  border-bottom: 1px solid var(--border-hairline, rgba(31, 35, 38, 0.1));
  display: flex;
  align-items: center;
  padding: 0 1.25rem;
}

.admin-main {
  padding: 1.25rem 1.5rem;
  overflow-y: auto;
}

.admin-main-inner {
  max-width: 1320px;
  margin: 0 auto;
}

@media (max-width: 768px) {
  .hidden-mobile {
    display: none;
  }
  .admin-main {
    padding: 1rem;
  }
}
</style>
