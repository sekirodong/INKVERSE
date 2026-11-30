// Admin system TypeScript type definitions

export interface AdminUser {
  id: number
  username: string
  email: string
  is_active: boolean
  created_at: string
  updated_at: string
  roles?: Role[]
}

export interface Role {
  id: number
  name: string
  description?: string
  created_at: string
  updated_at: string
  permissions?: Permission[]
}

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
  created_at: string
  updated_at: string
}

export interface Dictionary {
  id: number
  type: string
  code: string
  label: string
  value?: string
  sort_order: number
  is_enabled: boolean
  remark?: string
  created_at: string
  updated_at: string
}

export interface AuditLog {
  id: number
  user_id: number
  username: string
  operation: string
  resource_type: string
  resource_id?: string
  details?: any
  ip_address?: string
  user_agent?: string
  status: 'success' | 'failure'
  error_message?: string
  created_at: string
}

export interface ApiResponse<T = any> {
  ok: boolean
  data?: T
  error?: string
  error_code?: string
}

export interface PaginatedResponse<T = any> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}
