<!--
  Permission Button Component
  Displays button only if user has required permission
  
  Requirements: 2.7, 7.3
-->
<template>
  <el-button
    v-if="hasPermission(permission)"
    v-bind="$attrs"
    @click="handleClick"
  >
    <slot />
  </el-button>
</template>

<script setup lang="ts">
import { usePermission } from '../composables/usePermission'

interface Props {
  permission: string
}

const props = defineProps<Props>()
const emit = defineEmits<{
  click: [event: MouseEvent]
}>()

const { hasPermission } = usePermission()

const handleClick = (event: MouseEvent) => {
  emit('click', event)
}
</script>

<style scoped>
/* Inherit all button styles from Element Plus */
</style>
