import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { RouteRecordRaw } from 'vue-router'

export interface Permission {
  id: number
  name: string
  code: string
  type: 'menu' | 'button' | 'api'
  parent_id?: number
  path?: string
  component?: string
  icon?: string
  sort_order: number
}

export const usePermissionStore = defineStore('admin-permission', () => {
  const permissions = ref<string[]>([])
  const menuTree = ref<Permission[]>([])
  const routes = ref<RouteRecordRaw[]>([])

  const loadPermissions = (userPermissions: string[]) => {
    permissions.value = userPermissions
  }

  const checkPermission = (permissionCode: string): boolean => {
    return permissions.value.includes(permissionCode)
  }

  const generateRoutes = (menuPermissions: Permission[]): RouteRecordRaw[] => {
    menuTree.value = menuPermissions
    
    // Convert permissions to routes
    const generatedRoutes: RouteRecordRaw[] = menuPermissions
      .filter(p => p.type === 'menu' && p.path)
      .map(p => ({
        path: p.path!,
        name: p.code,
        component: () => import(`../views/${p.component}.vue`),
        meta: {
          title: p.name,
          icon: p.icon,
          permission: p.code
        }
      }))

    routes.value = generatedRoutes
    return generatedRoutes
  }

  return {
    permissions,
    menuTree,
    routes,
    loadPermissions,
    checkPermission,
    generateRoutes
  }
})
