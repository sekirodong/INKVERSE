# 墨见浮生管理后台系统 - API文档

Task: 16.4 编写API文档
Feature: astryx-admin-system

## 目录

1. [概述](#概述)
2. [认证](#认证)
3. [通用响应格式](#通用响应格式)
4. [错误码](#错误码)
5. [认证API](#认证api)
6. [用户管理API](#用户管理api)
7. [角色管理API](#角色管理api)
8. [权限管理API](#权限管理api)
9. [字典管理API](#字典管理api)
10. [审计日志API](#审计日志api)
11. [占卜管理API](#占卜管理api)
12. [匹配管理API](#匹配管理api)

## 概述

管理后台系统API基于RESTful设计，使用JSON格式进行数据交换。所有API端点都以 `/api/admin/` 为前缀。

**Base URL**: `https://api.astryx.top/api/admin`

**Content-Type**: `application/json`

## 认证

管理后台使用JWT（JSON Web Token）进行身份认证。

### 认证流程

1. 使用用户名和密码调用登录接口获取访问令牌（access_token）和刷新令牌（refresh_token）
2. 在后续请求的Header中携带访问令牌：`Authorization: Bearer <access_token>`
3. 访问令牌过期后，使用刷新令牌获取新的访问令牌
4. 登出时调用登出接口将令牌加入黑名单

### 令牌有效期

- 访问令牌（Access Token）：1小时
- 刷新令牌（Refresh Token）：30天

## 通用响应格式

### 成功响应

```json
{
  "ok": true,
  "data": {
    // 响应数据
  },
  "message": "操作成功"
}
```

### 失败响应

```json
{
  "ok": false,
  "error": "错误描述",
  "error_code": "ERROR_CODE"
}
```

### 分页响应

```json
{
  "ok": true,
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "per_page": 20,
    "pages": 5
  }
}
```

## 错误码

| 错误码 | HTTP状态码 | 说明 |
|--------|-----------|------|
| `BAD_REQUEST` | 400 | 请求参数错误 |
| `UNAUTHORIZED` | 401 | 未登录或会话已过期 |
| `TOKEN_EXPIRED` | 401 | 令牌已过期 |
| `INVALID_TOKEN` | 401 | 无效的令牌 |
| `MISSING_TOKEN` | 401 | 缺少认证令牌 |
| `TOKEN_REVOKED` | 401 | 令牌已被撤销 |
| `FORBIDDEN` | 403 | 无权访问此资源 |
| `NOT_FOUND` | 404 | 资源不存在 |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |

---

## 认证API

### 1. 管理员登录

**端点**: `POST /auth/login`

**权限**: 无需认证

**请求体**:
```json
{
  "username": "admin",
  "password": "Admin123!@#"
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "access_token": "<JWT_ACCESS_TOKEN>",
    "refresh_token": "<JWT_REFRESH_TOKEN>",
    "user": {
      "id": 1,
      "username": "admin",
      "email": "admin@astryx.top",
      "is_active": true,
      "created_at": "2026-03-20T10:00:00Z"
    }
  }
}
```

**失败响应** (401):
```json
{
  "ok": false,
  "error": "用户名或密码错误",
  "error_code": "INVALID_CREDENTIALS"
}
```

**失败响应** (423):
```json
{
  "ok": false,
  "error": "账户已被锁定，请15分钟后重试",
  "error_code": "ACCOUNT_LOCKED"
}
```

### 2. 刷新令牌

**端点**: `POST /auth/refresh`

**权限**: 需要刷新令牌

**请求头**:
```
Authorization: Bearer <refresh_token>
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "access_token": "<JWT_ACCESS_TOKEN>"
  }
}
```

### 3. 登出

**端点**: `POST /auth/logout`

**权限**: 需要访问令牌

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "ok": true,
  "message": "登出成功"
}
```

### 4. 获取当前用户信息

**端点**: `GET /auth/me`

**权限**: 需要访问令牌

**请求头**:
```
Authorization: Bearer <access_token>
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@astryx.top",
    "is_active": true,
    "roles": [
      {
        "id": 1,
        "name": "超级管理员",
        "code": "super_admin"
      }
    ],
    "permissions": ["user:view", "user:create", "user:edit", "user:delete"],
    "created_at": "2026-03-20T10:00:00Z"
  }
}
```

---

## 用户管理API

### 1. 获取用户列表

**端点**: `GET /users`

**权限**: `user:view`

**查询参数**:
- `page` (int, 可选): 页码，默认1
- `per_page` (int, 可选): 每页数量，默认20
- `username` (string, 可选): 用户名搜索
- `email` (string, 可选): 邮箱搜索
- `is_active` (boolean, 可选): 是否启用

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "items": [
      {
        "id": 1,
        "username": "admin",
        "email": "admin@astryx.top",
        "is_active": true,
        "roles": [
          {
            "id": 1,
            "name": "超级管理员"
          }
        ],
        "created_at": "2026-03-20T10:00:00Z",
        "updated_at": "2026-03-20T10:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 20,
    "pages": 1
  }
}
```

### 2. 创建用户

**端点**: `POST /users`

**权限**: `user:create`

**请求体**:
```json
{
  "username": "newuser",
  "email": "newuser@astryx.top",
  "password": "Password123!",
  "is_active": true
}
```

**成功响应** (201):
```json
{
  "ok": true,
  "data": {
    "id": 2,
    "username": "newuser",
    "email": "newuser@astryx.top",
    "is_active": true,
    "created_at": "2026-03-22T10:00:00Z"
  },
  "message": "用户创建成功"
}
```

### 3. 获取用户详情

**端点**: `GET /users/:id`

**权限**: `user:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 1,
    "username": "admin",
    "email": "admin@astryx.top",
    "is_active": true,
    "roles": [
      {
        "id": 1,
        "name": "超级管理员",
        "code": "super_admin"
      }
    ],
    "created_at": "2026-03-20T10:00:00Z",
    "updated_at": "2026-03-20T10:00:00Z"
  }
}
```

### 4. 更新用户

**端点**: `PUT /users/:id`

**权限**: `user:edit`

**请求体**:
```json
{
  "email": "newemail@astryx.top",
  "is_active": false
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 1,
    "username": "admin",
    "email": "newemail@astryx.top",
    "is_active": false,
    "updated_at": "2026-03-22T11:00:00Z"
  },
  "message": "用户更新成功"
}
```

### 5. 删除用户（软删除）

**端点**: `DELETE /users/:id`

**权限**: `user:delete`

**成功响应** (200):
```json
{
  "ok": true,
  "message": "用户删除成功"
}
```

### 6. 为用户分配角色

**端点**: `POST /users/:id/roles`

**权限**: `user:assign_role`

**请求体**:
```json
{
  "role_ids": [1, 2, 3]
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "message": "角色分配成功"
}
```

---

## 角色管理API

### 1. 获取角色列表

**端点**: `GET /roles`

**权限**: `role:view`

**查询参数**:
- `page` (int, 可选): 页码
- `per_page` (int, 可选): 每页数量
- `name` (string, 可选): 角色名称搜索

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "items": [
      {
        "id": 1,
        "name": "超级管理员",
        "code": "super_admin",
        "description": "拥有所有权限",
        "permission_count": 50,
        "created_at": "2026-03-20T10:00:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "per_page": 20,
    "pages": 1
  }
}
```

### 2. 创建角色

**端点**: `POST /roles`

**权限**: `role:create`

**请求体**:
```json
{
  "name": "内容管理员",
  "code": "content_admin",
  "description": "管理占卜内容"
}
```

**成功响应** (201):
```json
{
  "ok": true,
  "data": {
    "id": 2,
    "name": "内容管理员",
    "code": "content_admin",
    "description": "管理占卜内容",
    "created_at": "2026-03-22T10:00:00Z"
  },
  "message": "角色创建成功"
}
```

### 3. 获取角色详情

**端点**: `GET /roles/:id`

**权限**: `role:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 1,
    "name": "超级管理员",
    "code": "super_admin",
    "description": "拥有所有权限",
    "permissions": [
      {
        "id": 1,
        "name": "查看用户",
        "code": "user:view"
      }
    ],
    "created_at": "2026-03-20T10:00:00Z"
  }
}
```

### 4. 更新角色

**端点**: `PUT /roles/:id`

**权限**: `role:edit`

**请求体**:
```json
{
  "name": "内容管理员（更新）",
  "description": "管理所有占卜内容"
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 2,
    "name": "内容管理员（更新）",
    "description": "管理所有占卜内容",
    "updated_at": "2026-03-22T11:00:00Z"
  },
  "message": "角色更新成功"
}
```

### 5. 删除角色

**端点**: `DELETE /roles/:id`

**权限**: `role:delete`

**成功响应** (200):
```json
{
  "ok": true,
  "message": "角色删除成功"
}
```

### 6. 为角色分配权限

**端点**: `POST /roles/:id/permissions`

**权限**: `role:assign_permission`

**请求体**:
```json
{
  "permission_ids": [1, 2, 3, 4, 5]
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "message": "权限分配成功"
}
```

---

## 权限管理API

### 1. 获取权限列表

**端点**: `GET /permissions`

**权限**: `permission:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": [
    {
      "id": 1,
      "name": "查看用户",
      "code": "user:view",
      "type": "menu",
      "parent_id": null,
      "created_at": "2026-03-20T10:00:00Z"
    }
  ]
}
```

### 2. 获取权限树

**端点**: `GET /permissions/tree`

**权限**: `permission:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": [
    {
      "id": 1,
      "name": "用户管理",
      "code": "user",
      "type": "menu",
      "children": [
        {
          "id": 2,
          "name": "查看用户",
          "code": "user:view",
          "type": "action",
          "children": []
        }
      ]
    }
  ]
}
```

### 3. 创建权限

**端点**: `POST /permissions`

**权限**: `permission:create`

**请求体**:
```json
{
  "name": "导出数据",
  "code": "data:export",
  "type": "action",
  "parent_id": 5
}
```

**成功响应** (201):
```json
{
  "ok": true,
  "data": {
    "id": 51,
    "name": "导出数据",
    "code": "data:export",
    "type": "action",
    "parent_id": 5,
    "created_at": "2026-03-22T10:00:00Z"
  },
  "message": "权限创建成功"
}
```

---

## 字典管理API

### 1. 获取字典列表

**端点**: `GET /dictionaries`

**权限**: `dictionary:view`

**查询参数**:
- `type` (string, 可选): 字典类型
- `is_active` (boolean, 可选): 是否启用

**成功响应** (200):
```json
{
  "ok": true,
  "data": [
    {
      "id": 1,
      "type": "gender",
      "code": "male",
      "label": "男",
      "value": "1",
      "sort_order": 1,
      "is_active": true,
      "created_at": "2026-03-20T10:00:00Z"
    }
  ]
}
```

### 2. 创建字典项

**端点**: `POST /dictionaries`

**权限**: `dictionary:create`

**请求体**:
```json
{
  "type": "gender",
  "code": "other",
  "label": "其他",
  "value": "3",
  "sort_order": 3,
  "is_active": true
}
```

**成功响应** (201):
```json
{
  "ok": true,
  "data": {
    "id": 3,
    "type": "gender",
    "code": "other",
    "label": "其他",
    "value": "3",
    "sort_order": 3,
    "is_active": true,
    "created_at": "2026-03-22T10:00:00Z"
  },
  "message": "字典项创建成功"
}
```

### 3. 更新字典项

**端点**: `PUT /dictionaries/:id`

**权限**: `dictionary:edit`

**请求体**:
```json
{
  "label": "其他性别",
  "sort_order": 4
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 3,
    "label": "其他性别",
    "sort_order": 4,
    "updated_at": "2026-03-22T11:00:00Z"
  },
  "message": "字典项更新成功"
}
```

### 4. 删除字典项

**端点**: `DELETE /dictionaries/:id`

**权限**: `dictionary:delete`

**成功响应** (200):
```json
{
  "ok": true,
  "message": "字典项删除成功"
}
```

### 5. 切换字典项状态

**端点**: `PUT /dictionaries/:id/toggle`

**权限**: `dictionary:edit`

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "id": 3,
    "is_active": false
  },
  "message": "字典项状态已更新"
}
```

---

## 审计日志API

### 1. 查询审计日志

**端点**: `GET /audit-logs`

**权限**: `audit:view`

**查询参数**:
- `page` (int, 可选): 页码
- `per_page` (int, 可选): 每页数量
- `user_id` (int, 可选): 操作用户ID
- `action` (string, 可选): 操作类型
- `resource_type` (string, 可选): 资源类型
- `status` (string, 可选): 操作状态（success/failure）
- `start_time` (string, 可选): 开始时间（ISO 8601格式）
- `end_time` (string, 可选): 结束时间（ISO 8601格式）

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "items": [
      {
        "id": 1,
        "user_id": 1,
        "username": "admin",
        "action": "create",
        "resource_type": "user",
        "resource_id": 2,
        "details": {
          "username": "newuser",
          "email": "newuser@astryx.top"
        },
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0...",
        "status": "success",
        "created_at": "2026-03-22T10:00:00Z"
      }
    ],
    "total": 100,
    "page": 1,
    "per_page": 20,
    "pages": 5
  }
}
```

---

## 占卜管理API

### 1. MBTI题库管理

#### 获取MBTI题目列表

**端点**: `GET /divination/mbti/questions`

**权限**: `divination:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": [
    {
      "id": 1,
      "question": "你更喜欢...",
      "options": [
        {"key": "E", "text": "与人交往"},
        {"key": "I", "text": "独处思考"}
      ],
      "dimension": "EI",
      "sort_order": 1,
      "is_active": true
    }
  ]
}
```

#### 创建MBTI题目

**端点**: `POST /divination/mbti/questions`

**权限**: `divination:create`

**请求体**:
```json
{
  "question": "你更倾向于...",
  "options": [
    {"key": "S", "text": "关注细节"},
    {"key": "N", "text": "关注整体"}
  ],
  "dimension": "SN",
  "sort_order": 10
}
```

### 2. 塔罗牌管理

#### 获取塔罗牌列表

**端点**: `GET /divination/tarot/cards`

**权限**: `divination:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": [
    {
      "id": 1,
      "name": "愚者",
      "name_en": "The Fool",
      "number": 0,
      "suit": "major",
      "upright_meaning": "新开始、冒险...",
      "reversed_meaning": "鲁莽、冲动...",
      "image_url": "tarot/fool.jpg"
    }
  ]
}
```

### 3. 八字解读管理

#### 获取八字内容列表

**端点**: `GET /divination/bazi/content`

**权限**: `divination:view`

### 4. 占卜订单查询

**端点**: `GET /divination/orders`

**权限**: `divination:view`

**查询参数**:
- `page` (int): 页码
- `per_page` (int): 每页数量
- `type` (string): 占卜类型（mbti/tarot/bazi）
- `user_id` (int): 用户ID
- `start_date` (string): 开始日期
- `end_date` (string): 结束日期

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "items": [
      {
        "id": 1,
        "user_id": 100,
        "type": "mbti",
        "result": "INTJ",
        "ink_coins_spent": 50,
        "created_at": "2026-03-22T10:00:00Z"
      }
    ],
    "total": 50,
    "page": 1,
    "per_page": 20
  }
}
```

### 5. 导出订单数据

**端点**: `GET /divination/orders/export`

**权限**: `divination:export`

**查询参数**: 同订单查询

**成功响应** (200):
返回CSV文件下载

---

## 匹配管理API

### 1. 获取待审核资料列表

**端点**: `GET /matching/profiles/pending`

**权限**: `matching:review`

**查询参数**:
- `page` (int): 页码
- `per_page` (int): 每页数量

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "items": [
      {
        "id": 1,
        "user_id": 100,
        "nickname": "小明",
        "age": 25,
        "gender": "male",
        "bio": "喜欢旅游和摄影",
        "photos": ["/uploads/photo1.jpg"],
        "status": "pending",
        "submitted_at": "2026-03-22T10:00:00Z"
      }
    ],
    "total": 10,
    "page": 1,
    "per_page": 20
  }
}
```

### 2. 批准资料

**端点**: `POST /matching/profiles/:id/approve`

**权限**: `matching:approve`

**成功响应** (200):
```json
{
  "ok": true,
  "message": "资料已批准"
}
```

### 3. 拒绝资料

**端点**: `POST /matching/profiles/:id/reject`

**权限**: `matching:reject`

**请求体**:
```json
{
  "reason": "照片不符合要求"
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "message": "资料已拒绝"
}
```

### 4. 获取匹配配置

**端点**: `GET /matching/config`

**权限**: `matching:config:view`

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "min_age_gap": 5,
    "max_distance_km": 50,
    "mbti_weight": 0.3,
    "interest_weight": 0.4,
    "location_weight": 0.3
  }
}
```

### 5. 更新匹配配置

**端点**: `PUT /matching/config`

**权限**: `matching:config:edit`

**请求体**:
```json
{
  "min_age_gap": 3,
  "max_distance_km": 100
}
```

**成功响应** (200):
```json
{
  "ok": true,
  "data": {
    "min_age_gap": 3,
    "max_distance_km": 100
  },
  "message": "配置更新成功"
}
```

---

## 附录

### 数据类型说明

#### 用户状态
- `true`: 启用
- `false`: 禁用

#### 权限类型
- `menu`: 菜单权限
- `action`: 操作权限

#### 审计日志状态
- `success`: 成功
- `failure`: 失败

#### 占卜类型
- `mbti`: MBTI性格测试
- `tarot`: 塔罗占卜
- `bazi`: 八字算命

#### 匹配资料状态
- `pending`: 待审核
- `approved`: 已批准
- `rejected`: 已拒绝

### 速率限制

为防止滥用，API实施以下速率限制：

- 登录接口：每IP每分钟最多5次请求
- 其他接口：每用户每分钟最多100次请求

超过限制将返回429状态码。

### 版本控制

当前API版本：v1

未来版本更新将通过URL路径区分：`/api/admin/v2/...`

---

最后更新：2026-03-22
