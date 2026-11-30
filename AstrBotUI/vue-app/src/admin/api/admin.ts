import axios, { type AxiosInstance } from 'axios'
import { setupInterceptors } from './interceptors'
import type {
  LoginRequest,
  LoginResponse,
  RefreshTokenRequest,
  RefreshTokenResponse,
  LogoutRequest,
  AdminUser,
  CreateUserRequest,
  UpdateUserRequest,
  AssignRolesRequest,
  UsersListResponse,
  Role,
  CreateRoleRequest,
  UpdateRoleRequest,
  AssignPermissionsRequest,
  RolesListResponse,
  Permission,
  CreatePermissionRequest,
  UpdatePermissionRequest,
  PermissionsListResponse,
  PermissionTreeResponse,
  Dictionary,
  CreateDictionaryRequest,
  UpdateDictionaryRequest,
  DictionariesListResponse,
  AuditLogsQueryParams,
  AuditLogsListResponse,
  MBTIQuestion,
  CreateMBTIQuestionRequest,
  UpdateMBTIQuestionRequest,
  TarotCard,
  CreateTarotCardRequest,
  UpdateTarotCardRequest,
  DivinationOrdersQueryParams,
  DivinationOrdersListResponse,
  PendingProfilesQueryParams,
  PendingProfilesListResponse,
  RejectProfileRequest,
  MatchingConfig,
  UpdateMatchingConfigRequest,
  PaginationParams,
  PaginationResponse
} from '../types/api'

// Use relative path so that in production the Nginx proxy forwards to the cloud backend.
// (Matches the pattern in src/services/api.ts)
const API_BASE_URL = '/api'

// Create axios instance for admin API
const adminAxios: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}/admin`,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Setup interceptors (request and response)
setupInterceptors(adminAxios)

// Auth API
export const adminApi = {
  // Authentication
  login: (data: LoginRequest): Promise<LoginResponse> =>
    adminAxios.post('/auth/login', data),

  logout: (data: LogoutRequest): Promise<void> =>
    adminAxios.post('/auth/logout', data),

  refreshToken: (data: RefreshTokenRequest): Promise<RefreshTokenResponse> =>
    adminAxios.post('/auth/refresh', data),

  getCurrentUser: (): Promise<AdminUser> =>
    adminAxios.get('/auth/me'),

  // Users
  getUsers: (params?: PaginationParams): Promise<UsersListResponse> =>
    adminAxios.get('/users', { params }),

  createUser: (data: CreateUserRequest): Promise<AdminUser> =>
    adminAxios.post('/users', data),

  getUser: (id: string | number): Promise<AdminUser> =>
    adminAxios.get(`/users/${id}`),

  updateUser: (id: string | number, data: UpdateUserRequest): Promise<AdminUser> =>
    adminAxios.put(`/users/${id}`, data),

  deleteUser: (id: string | number): Promise<void> =>
    adminAxios.delete(`/users/${id}`),

  assignRoles: (userId: string | number, data: AssignRolesRequest): Promise<void> =>
    adminAxios.post(`/users/${userId}/roles`, data),

  updateInkCoins: (userId: string | number, data: { ink_coins: number, operation: 'set' | 'add' | 'subtract' }): Promise<any> =>
    adminAxios.put(`/users/${userId}/ink-coins`, data),

  // Roles
  getRoles: (params?: PaginationParams): Promise<RolesListResponse> =>
    adminAxios.get('/roles', { params }),

  createRole: (data: CreateRoleRequest): Promise<Role> =>
    adminAxios.post('/roles', data),

  getRole: (id: number): Promise<Role> =>
    adminAxios.get(`/roles/${id}`),

  updateRole: (id: number, data: UpdateRoleRequest): Promise<Role> =>
    adminAxios.put(`/roles/${id}`, data),

  deleteRole: (id: number): Promise<void> =>
    adminAxios.delete(`/roles/${id}`),

  assignPermissions: (roleId: number, data: AssignPermissionsRequest): Promise<void> =>
    adminAxios.post(`/roles/${roleId}/permissions`, data),

  // Permissions
  getPermissions: (params?: PaginationParams): Promise<PermissionsListResponse> =>
    adminAxios.get('/permissions', { params }),

  getPermissionTree: (): Promise<PermissionTreeResponse> =>
    adminAxios.get('/permissions/tree'),

  createPermission: (data: CreatePermissionRequest): Promise<Permission> =>
    adminAxios.post('/permissions', data),

  updatePermission: (id: number, data: UpdatePermissionRequest): Promise<Permission> =>
    adminAxios.put(`/permissions/${id}`, data),

  deletePermission: (id: number): Promise<void> =>
    adminAxios.delete(`/permissions/${id}`),

  // Dictionary
  getDictionaries: (params?: PaginationParams): Promise<DictionariesListResponse> =>
    adminAxios.get('/dictionaries', { params }),

  createDictionary: (data: CreateDictionaryRequest): Promise<Dictionary> =>
    adminAxios.post('/dictionaries', data),

  updateDictionary: (id: number, data: UpdateDictionaryRequest): Promise<Dictionary> =>
    adminAxios.put(`/dictionaries/${id}`, data),

  deleteDictionary: (id: number): Promise<void> =>
    adminAxios.delete(`/dictionaries/${id}`),

  toggleDictionary: (id: number): Promise<Dictionary> =>
    adminAxios.put(`/dictionaries/${id}/toggle`),

  // Audit Logs
  getAuditLogs: (params?: AuditLogsQueryParams): Promise<AuditLogsListResponse> =>
    adminAxios.get('/audit-logs', { params }),

  // Divination Management
  getMBTIQuestions: (params?: PaginationParams): Promise<{ questions: MBTIQuestion[], pagination: PaginationResponse }> =>
    adminAxios.get('/divination/mbti/questions', { params }),

  createMBTIQuestion: (data: CreateMBTIQuestionRequest): Promise<MBTIQuestion> =>
    adminAxios.post('/divination/mbti/questions', data),

  updateMBTIQuestion: (id: number, data: UpdateMBTIQuestionRequest): Promise<MBTIQuestion> =>
    adminAxios.put(`/divination/mbti/questions/${id}`, data),

  deleteMBTIQuestion: (id: number): Promise<void> =>
    adminAxios.delete(`/divination/mbti/questions/${id}`),

  getTarotCards: (params?: PaginationParams): Promise<{ cards: TarotCard[], pagination: PaginationResponse }> =>
    adminAxios.get('/divination/tarot/cards', { params }),

  createTarotCard: (data: CreateTarotCardRequest): Promise<TarotCard> =>
    adminAxios.post('/divination/tarot/cards', data),

  updateTarotCard: (id: number, data: UpdateTarotCardRequest): Promise<TarotCard> =>
    adminAxios.put(`/divination/tarot/cards/${id}`, data),

  deleteTarotCard: (id: number): Promise<void> =>
    adminAxios.delete(`/divination/tarot/cards/${id}`),

  getDivinationOrders: (params?: DivinationOrdersQueryParams): Promise<DivinationOrdersListResponse> =>
    adminAxios.get('/divination/orders', { params }),

  exportDivinationOrders: (params?: DivinationOrdersQueryParams): Promise<Blob> =>
    adminAxios.get('/divination/orders/export', { params, responseType: 'blob' }),

  // Matching Management
  getPendingProfiles: (params?: PendingProfilesQueryParams): Promise<PendingProfilesListResponse> =>
    adminAxios.get('/matching/profiles/pending', { params }),

  approveProfile: (id: number): Promise<void> =>
    adminAxios.post(`/matching/profiles/${id}/approve`),

  rejectProfile: (id: number, data: RejectProfileRequest): Promise<void> =>
    adminAxios.post(`/matching/profiles/${id}/reject`, data),

  getMatchingConfig: (): Promise<MatchingConfig> =>
    adminAxios.get('/matching/config'),

  updateMatchingConfig: (data: UpdateMatchingConfigRequest): Promise<MatchingConfig> =>
    adminAxios.put('/matching/config', data),

  // Announcement Management
  announcements: {
    getList: (params?: PaginationParams): Promise<any> =>
      adminAxios.get('/announcements/list', { params }),
      
    create: (data: { title: string; content: string; priority?: number }): Promise<any> =>
      adminAxios.post('/announcements/create', data),
      
    updateStatus: (id: number, isActive: boolean): Promise<any> =>
      adminAxios.put(`/announcements/${id}/status`, { is_active: isActive }),
      
    delete: (id: number): Promise<any> =>
      adminAxios.delete(`/announcements/${id}`)
  }
}

export default adminAxios
