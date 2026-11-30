<template>
  <component :is="activeComponent" />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useDevice } from '../composables/useDevice'
import AppMobile from './AppMobile.vue'
import WebDashboard from './WebDashboard.vue'

const { isMobile } = useDevice()

const activeComponent = computed(() => {
  return isMobile.value ? AppMobile : WebDashboard
})
</script>
