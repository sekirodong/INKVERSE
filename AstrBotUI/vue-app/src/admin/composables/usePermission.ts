import { computed } from 'vue'
import { usePermissionStore } from '../stores/permission'

export function usePermission() {
  const permissionStore = usePermissionStore()

  const permissions = computed(() => permissionStore.permissions)
  const menuTree = computed(() => permissionStore.menuTree)

  const hasPermission = (permissionCode: string): boolean => {
    return permissionStore.checkPermission(permissionCode)
  }

  const hasAnyPermission = (permissionCodes: string[]): boolean => {
    return permissionCodes.some(code => hasPermission(code))
  }

  const hasAllPermissions = (permissionCodes: string[]): boolean => {
    return permissionCodes.every(code => hasPermission(code))
  }

  return {
    permissions,
    menuTree,
    hasPermission,
    hasAnyPermission,
    hasAllPermissions
  }
}
