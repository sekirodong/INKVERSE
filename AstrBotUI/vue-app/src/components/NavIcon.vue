<script setup lang="ts">
import { Sparkles, Compass, Heart, User, Star, Scroll, Calculator } from 'lucide-vue-next'

defineProps<{
  name: string
  size?: number
}>()

const icons: Record<string, any> = {
  Sparkles,
  Compass,
  Heart,
  User,
  Star,
  Scroll,
  Calculator
}
</script>

<template>
  <component :is="icons[name]" :size="size || 20" />
</template>
