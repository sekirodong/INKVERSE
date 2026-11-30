<template>
  <div class="error-page">
    <h1>404</h1>
    <p>抱歉，页面不存在</p>
    <el-button type="primary" @click="goHome">返回首页</el-button>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

const goHome = () => {
  router.push('/admin/dashboard')
}
</script>

<style scoped>
.error-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
}

h1 {
  font-size: 72px;
  margin: 0;
  color: #409EFF;
}

p {
  font-size: 18px;
  margin: 20px 0;
}
</style>
