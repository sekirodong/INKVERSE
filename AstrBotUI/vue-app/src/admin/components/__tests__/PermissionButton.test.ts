import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import PermissionButton from '../PermissionButton.vue'
import { usePermissionStore } from '../../stores/permission'

describe('PermissionButton Component', () => {
  let permissionStore: any

  beforeEach(() => {
    setActivePinia(createPinia())
    permissionStore = usePermissionStore()
  })

  it('should render button when user has required permission', () => {
    permissionStore.permissions = ['users:create', 'users:view']

    const wrapper = mount(PermissionButton, {
      props: {
        permission: 'users:create'
      },
      slots: {
        default: '创建用户'
      }
    })

    expect(wrapper.html()).toBeTruthy()
    expect(wrapper.html()).not.toBe('<!--v-if-->')
  })

  it('should not render button when user lacks required permission', () => {
    permissionStore.permissions = ['users:create', 'users:view']

    const wrapper = mount(PermissionButton, {
      props: {
        permission: 'users:delete'
      },
      slots: {
        default: '删除用户'
      }
    })

    expect(wrapper.html()).toBe('<!--v-if-->')
  })

  it('should not render button when user has no permissions', () => {
    permissionStore.permissions = []

    const wrapper = mount(PermissionButton, {
      props: {
        permission: 'users:create'
      },
      slots: {
        default: '创建用户'
      }
    })

    expect(wrapper.html()).toBe('<!--v-if-->')
  })
})
