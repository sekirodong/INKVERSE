/**
 * Admin API Type Definitions
 * 
 * Defines TypeScript types for all admin API requests and responses
 * Requirements: 12.6, 14.1, 14.2, 14.3
 */

// ============================================================================
// Common Types
// ============================================================================

export interface PaginationParams {
  page?: number
  page_size?: number
}

export interface PaginationResponse {
  page: number
  page_size: number
  total: number
  pages: number
}

export interface ApiResponse<T = any> {
  ok: boolean
  data?: T
  error?: string
  error_code?: string
}

// ============================================================================
// Authentication Types (14.1)
// ============================================================================

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  user: AdminUser
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface RefreshTokenResponse {
  access_token: string
}

export interface LogoutRequest {
  access_token: string
  refresh_token: string
}

// ============================================================================
// User Management Types (14.2)
// ============================================================================

export interface AdminUser {
  id: number
  username: string
  email: string
  status: 'active' | 'inactive' | 'locked'
  roles: Role[]
  permissions: string[]
  created_at: string
  updated_at: string
  ink_coins?: number  // 墨币余额
  is_active?: boolean  // 是否激活
}

export interface CreateUserRequest {
  username: string
  password: string
  email: string
  status?: 'active' | 'inactive'
}

export interface UpdateUserRequest {
  username?: string
  email?: string
  password?: string
  status?: 'active' | 'inactive' | 'locked'
}

export interface AssignRolesRequest {
  role_ids: number[]
}

export interface UsersListResponse {
  users: AdminUser[]
  pagination: PaginationResponse
}

// ============================================================================
// Role & Permission Types (14.2)
// ============================================================================

export interface Role {
  id: number
  name: string
  code: string
  description?: string
  permissions: Permission[]
  created_at: string
  updated_at: string
}

export interface Permission {
  id: number
  name: string
  code: string
  type: 'menu' | 'button' | 'api'
  parent_id?: number
  children?: Permission[]
  created_at: string
  updated_at: string
}

export interface CreateRoleRequest {
  name: string
  code: string
  description?: string
}

export interface UpdateRoleRequest {
  name?: string
  code?: string
  description?: string
}

export interface AssignPermissionsRequest {
  permission_ids: number[]
}

export interface CreatePermissionRequest {
  name: string
  code: string
  type: 'menu' | 'button' | 'api'
  parent_id?: number
}

export interface UpdatePermissionRequest {
  name?: string
  code?: string
  type?: 'menu' | 'button' | 'api'
  parent_id?: number
}

export interface RolesListResponse {
  roles: Role[]
  pagination: PaginationResponse
}

export interface PermissionsListResponse {
  permissions: Permission[]
  pagination: PaginationResponse
}

export interface PermissionTreeResponse {
  tree: Permission[]
}

// ============================================================================
// Dictionary Types (14.3)
// ============================================================================

export interface Dictionary {
  id: number
  type: string
  code: string
  label: string
  value: string
  sort_order: number
  status: 'enabled' | 'disabled'
  created_at: string
  updated_at: string
}

export interface CreateDictionaryRequest {
  type: string
  code: string
  label: string
  value: string
  sort_order?: number
  status?: 'enabled' | 'disabled'
}

export interface UpdateDictionaryRequest {
  type?: string
  code?: string
  label?: string
  value?: string
  sort_order?: number
  status?: 'enabled' | 'disabled'
}

export interface DictionariesListResponse {
  dictionaries: Dictionary[]
  pagination: PaginationResponse
}

// ============================================================================
// Audit Log Types (14.3)
// ============================================================================

export interface AuditLog {
  id: number
  user_id: number
  username: string
  operation: string
  resource_type: string
  resource_id?: number
  details?: string
  ip_address: string
  user_agent: string
  status: 'success' | 'failure'
  created_at: string
}

export interface AuditLogsQueryParams extends PaginationParams {
  user_id?: number
  operation?: string
  resource_type?: string
  status?: 'success' | 'failure'
  start_date?: string
  end_date?: string
}

export interface AuditLogsListResponse {
  logs: AuditLog[]
  pagination: PaginationResponse
}

// ============================================================================
// Divination Management Types (14.3)
// ============================================================================

export interface MBTIQuestion {
  id: number
  question: string
  options: string[]
  dimension: string
  created_at: string
  updated_at: string
}

export interface TarotCard {
  id: number
  name: string
  description: string
  upright_meaning: string
  reversed_meaning: string
  image_url?: string
  created_at: string
  updated_at: string
}

export interface DivinationOrder {
  id: number
  user_id: number
  type: 'mbti' | 'tarot' | 'bazi'
  result: any
  created_at: string
}

export interface DivinationOrdersQueryParams extends PaginationParams {
  user_id?: number
  type?: 'mbti' | 'tarot' | 'bazi'
  start_date?: string
  end_date?: string
}

export interface DivinationOrdersListResponse {
  orders: DivinationOrder[]
  pagination: PaginationResponse
}

export interface CreateMBTIQuestionRequest {
  question: string
  options: string[]
  dimension: string
}

export interface UpdateMBTIQuestionRequest {
  question?: string
  options?: string[]
  dimension?: string
}

export interface CreateTarotCardRequest {
  name: string
  description: string
  upright_meaning: string
  reversed_meaning: string
  image_url?: string
}

export interface UpdateTarotCardRequest {
  name?: string
  description?: string
  upright_meaning?: string
  reversed_meaning?: string
  image_url?: string
}

// ============================================================================
// Matching Management Types (14.3)
// ============================================================================

export interface PeachBlossomProfile {
  id: number
  user_id: number
  nickname: string
  gender: string
  age: number
  location: string
  interests: string[]
  mbti_type?: string
  status: 'pending' | 'approved' | 'rejected'
  created_at: string
  updated_at: string
}

export interface MatchingConfig {
  mbti_weight: number
  distance_weight: number
  age_weight: number
  interests_weight: number
  max_distance_km?: number
  age_range?: number
}

export interface PendingProfilesQueryParams extends PaginationParams {
  status?: 'pending' | 'approved' | 'rejected'
}

export interface PendingProfilesListResponse {
  profiles: PeachBlossomProfile[]
  pagination: PaginationResponse
}

export interface RejectProfileRequest {
  reason: string
}

export interface UpdateMatchingConfigRequest {
  mbti_weight?: number
  distance_weight?: number
  age_weight?: number
  interests_weight?: number
  max_distance_km?: number
  age_range?: number
}
