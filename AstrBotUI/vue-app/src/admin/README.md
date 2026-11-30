# 管理后台前端模块

管理后台前端位于 `src/admin/`，基于 Vue 3、Vue Router、Pinia、Element Plus、Axios 和 TypeScript。路由由 `src/admin/router/index.ts` 定义，并在用户端主路由 `src/router/index.ts` 中展开。

## 技术栈

版本以 `package.json` 为准：

- Vue `^3.4.0`
- Vue Router `^4.6.4`
- Pinia `^3.0.4`
- Element Plus `^2.13.5`
- Axios `^1.13.6`
- TypeScript `^5.3.0`
- Vitest `^1.1.0`

## 目录结构

```text
src/admin/
├── api/
│   ├── admin.ts                 # 管理后台 API 封装，baseURL=/api/admin
│   ├── interceptors.ts          # JWT 注入、刷新和错误处理
│   └── __tests__/
├── components/
│   ├── Layout.vue
│   ├── Header.vue
│   ├── Sidebar.vue
│   ├── PermissionButton.vue
│   └── __tests__/
├── composables/
│   ├── useAuth.ts
│   └── usePermission.ts
├── router/
│   ├── index.ts                 # 管理后台路由表
│   ├── guards.ts                # 独立鉴权和权限守卫
│   └── __tests__/
├── stores/
│   ├── auth.ts
│   └── permission.ts
├── types/
│   ├── index.ts
│   └── api.ts
└── views/
    ├── Login.vue
    ├── Dashboard.vue
    ├── 403.vue
    ├── 404.vue
    ├── users/
    ├── roles/
    ├── permissions/
    ├── dictionary/
    ├── audit/
    ├── announcement/
    ├── divination/
    ├── matching/
    └── __tests__/
```

当前目录结构只以上方列出的文件为准；旧版示例中的额外 composable、store 和 type 文件未在当前代码中保留。

## 路由

| Path | Component | Permission |
|---|---|---|
| `/admin/login` | `views/Login.vue` | 无 |
| `/admin/dashboard` | `views/Dashboard.vue` | 登录 |
| `/admin/users` | `views/users/UserList.vue` | `user:read` |
| `/admin/roles` | `views/roles/RoleList.vue` | `role:read` |
| `/admin/permissions` | `views/permissions/PermissionTree.vue` | `permission:read` |
| `/admin/dictionary` | `views/dictionary/DictionaryList.vue` | `dictionary:read` |
| `/admin/audit` | `views/audit/AuditLog.vue` | `audit:read` |
| `/admin/announcements` | `views/announcement/AnnouncementList.vue` | 登录 |
| `/admin/divination/mbti` | `views/divination/MBTIQuestions.vue` | `divination:read` |
| `/admin/divination/tarot` | `views/divination/TarotCards.vue` | `divination:read` |
| `/admin/divination/bazi` | `views/divination/BaziContent.vue` | `divination:read` |
| `/admin/divination/orders` | `views/divination/DivinationOrders.vue` | `divination:read` |
| `/admin/matching/profiles` | `views/matching/ProfileReview.vue` | `matching:read` |
| `/admin/matching/config` | `views/matching/MatchingConfig.vue` | `matching:read` |
| `/admin/403` | `views/403.vue` | 无 |
| `/admin/404` | `views/404.vue` | 无 |

## 鉴权和权限

- `router/guards.ts` 使用 admin auth store 和 permission store 判断登录态和权限。
- Access token 存储在 `localStorage.admin_access_token`。
- Refresh token 存储在 `localStorage.admin_refresh_token`。
- API 请求由 `api/interceptors.ts` 自动添加 `Authorization: Bearer <token>`。
- 401 时尝试调用 `/api/admin/auth/refresh` 刷新 token。
- 刷新失败会清除本地认证数据并跳转 `/admin/login`。

## API 封装

`api/admin.ts` 创建 Axios 实例：

```ts
const API_BASE_URL = '/api'
const adminAxios = axios.create({
  baseURL: `${API_BASE_URL}/admin`,
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})
```

主要 API 分组：

- Auth：登录、登出、刷新、当前用户。
- Users：用户列表、创建、更新、删除、角色分配、墨币调整。
- Roles：角色 CRUD、权限分配。
- Permissions：权限 CRUD、权限树。
- Dictionary：字典 CRUD。
- Audit：审计日志查询。
- Divination：MBTI 题库、塔罗牌、八字内容、订单。
- Matching：资料审核、算法配置。

## 开发命令

在 `AstrBotUI/vue-app` 下执行：

```bash
npm install
npm run dev
npm run test
npm run build:check
```

管理后台通过桌面端 dev server 访问：`http://localhost:5173/admin/login`。

## 后端依赖

管理后台前端依赖后端 `/api/admin/*` 路由。后端模块位于：

- `AstrBot/app/admin/routes/`
- `AstrBot/app/admin/services/`
- `AstrBot/app/admin/models/`
- `AstrBot/app/admin/utils/`

如新增管理后台页面，应同步检查后端路由、权限码、前端路由 meta 和 `PermissionButton` 使用。