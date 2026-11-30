/**
 * Toast 通知系统的 Composable
 * 提供全局的 toast 通知功能
 */

import { ref, readonly } from 'vue';

export interface Toast {
  id: number;
  message: string;
  type: 'success' | 'error' | 'warning' | 'info';
  duration: number;
  visible: boolean;
}

// 全局 toast 列表
const toasts = ref<Toast[]>([]);
let nextId = 0;

/**
 * 添加一个 toast 通知
 */
function addToast(
  message: string,
  type: 'success' | 'error' | 'warning' | 'info' = 'info',
  duration: number = 3000
): number {
  const id = nextId++;
  const toast: Toast = {
    id,
    message,
    type,
    duration,
    visible: true,
  };
  
  toasts.value.push(toast);
  
  // 自动移除
  if (duration > 0) {
    setTimeout(() => {
      removeToast(id);
    }, duration + 300); // 加上动画时间
  }
  
  return id;
}

/**
 * 移除一个 toast 通知
 */
function removeToast(id: number): void {
  const index = toasts.value.findIndex(t => t.id === id);
  if (index !== -1) {
    toasts.value[index].visible = false;
    // 等待动画完成后移除
    setTimeout(() => {
      toasts.value.splice(index, 1);
    }, 300);
  }
}

/**
 * 清除所有 toast 通知
 */
function clearToasts(): void {
  toasts.value.forEach(toast => {
    toast.visible = false;
  });
  setTimeout(() => {
    toasts.value = [];
  }, 300);
}

/**
 * 显示成功提示
 */
function showSuccess(message: string, duration?: number): number {
  return addToast(message, 'success', duration);
}

/**
 * 显示错误提示
 */
function showError(message: string, duration?: number): number {
  return addToast(message, 'error', duration);
}

/**
 * 显示警告提示
 */
function showWarning(message: string, duration?: number): number {
  return addToast(message, 'warning', duration);
}

/**
 * 显示信息提示
 */
function showInfo(message: string, duration?: number): number {
  return addToast(message, 'info', duration);
}

/**
 * useToast Composable
 */
export function useToast() {
  return {
    toasts: readonly(toasts),
    addToast,
    removeToast,
    clearToasts,
    showSuccess,
    showError,
    showWarning,
    showInfo,
  };
}
