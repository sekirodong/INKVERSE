import { ref, onMounted, onUnmounted } from 'vue'

export function useDevice() {
  const isMobile = ref(typeof window !== 'undefined' ? window.innerWidth <= 768 : false)

  const checkDevice = () => {
    isMobile.value = window.innerWidth <= 768
  }

  onMounted(() => {
    checkDevice()
    window.addEventListener('resize', checkDevice)
  })

  onUnmounted(() => {
    window.removeEventListener('resize', checkDevice)
  })

  return {
    isMobile,
  }
}
