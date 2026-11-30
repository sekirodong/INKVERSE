<template>
  <Transition name="toast">
    <div
      v-if="visible"
      :class="[
        'fixed top-4 right-4 z-50 max-w-md px-6 py-4 rounded-3xl shadow-lg',
        'flex items-center gap-3 font-ink',
        typeClasses
      ]"
      role="alert"
    >
      <component :is="iconComponent" :size="20" />
      <span class="flex-1">{{ message }}</span>
      <button
        @click="close"
        class="ml-2 hover:opacity-70 transition-opacity"
        aria-label="关闭"
      >
        <X :size="18" />
      </button>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue';
import { CheckCircle, AlertCircle, AlertTriangle, Info, X } from 'lucide-vue-next';

export interface ToastProps {
  message: string;
  type?: 'success' | 'error' | 'warning' | 'info';
  duration?: number; // 自动消失时间（毫秒），0 表示不自动消失
  visible?: boolean;
}

const props = withDefaults(defineProps<ToastProps>(), {
  type: 'info',
  duration: 3000,
  visible: true,
});

const emit = defineEmits<{
  close: [];
}>();

const visible = ref(props.visible);
let timer: number | null = null;

// 根据类型选择图标
const iconComponent = computed(() => {
  switch (props.type) {
    case 'success':
      return CheckCircle;
    case 'error':
      return AlertCircle;
    case 'warning':
      return AlertTriangle;
    case 'info':
    default:
      return Info;
  }
});

// 根据类型选择样式
const typeClasses = computed(() => {
  switch (props.type) {
    case 'success':
      return 'bg-bamboo text-white';
    case 'error':
      return 'bg-rouge text-white';
    case 'warning':
      return 'bg-gamboge text-ink';
    case 'info':
    default:
      return 'bg-paper text-ink border-2 border-ink';
  }
});

// 关闭提示
const close = () => {
  visible.value = false;
  if (timer) {
    clearTimeout(timer);
    timer = null;
  }
  emit('close');
};

// 自动消失
const startTimer = () => {
  if (props.duration > 0) {
    timer = window.setTimeout(() => {
      close();
    }, props.duration);
  }
};

// 监听 visible prop 变化
watch(() => props.visible, (newVal) => {
  visible.value = newVal;
  if (newVal) {
    startTimer();
  }
});

onMounted(() => {
  if (visible.value) {
    startTimer();
  }
});
</script>

<style scoped>
/* Toast 进入和离开动画 - 增强版 */
.toast-enter-active {
  animation: slideInRight 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.toast-leave-active {
  animation: slideOutUp 0.3s cubic-bezier(0.4, 0, 1, 1);
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(100%) scale(0.9);
  }
  to {
    opacity: 1;
    transform: translateX(0) scale(1);
  }
}

@keyframes slideOutUp {
  from {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
  to {
    opacity: 0;
    transform: translateY(-30px) scale(0.9);
  }
}

/* Toast 容器悬停效果 */
div[role="alert"]:hover {
  transform: scale(1.02);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
</style>
