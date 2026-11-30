# AstrBot API 文档

## 概述

AstrBot 提供完整的 RESTful API，支持用户认证、对话管理和 AI 生成功能。所有 API 端点返回 JSON 格式的响应。

**基础 URL**: `http://localhost:5000`

**API 版本**: v1

## 认证

大部分 API 端点需要用户认证。认证通过 HttpOnly Cookie 中的 `session_token` 实现。

### 认证流程

1. 用户通过 `/auth/login` 登录
2. 服务器返回 token 并设置 Cookie
3. 后续请求自动携带 Cookie 进行认证
4. 通过 `/auth/logout` 登出并清除 Cookie

## 统一响应格式

### 成功响应

```json
{
  "ok": true,
  "data": {
    // 响应数据
  },
  "message": "操作成功"  // 可选
}
```

### 错误响应

```json
{
  "ok": false,
  "error": "错误描述信息",
  "error_code": "ERROR_CODE",  // 可选
  "details": {}  // 可选，详细错误信息
}
```

### HTTP 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 202 | 已接受（异步任务） |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 503 | 服务不可用 |
| 504 | 网关超时 |

## API 端点

### 认证相关

#### 获取图形验证码

```http
GET /auth/captcha
```

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "captcha_id": "abc123",
    "image": "data:image/png;base64,..."  // 生产环境
    // 或
    "code": "ABCD"  // 开发环境（明文）
  }
}
```

---

#### 发送邮箱验证码

```http
POST /auth/send-code
Content-Type: application/json
```

**请求体**:

```json
{
  "email": "user@example.com",
  "purpose": "register",  // register/login/reset
  "captcha_id": "abc123",  // 可选
  "captcha_code": "ABCD"   // 可选
}
```

**响应示例**:

```json
{
  "ok": true,
  "message": "验证码已发送到您的邮箱"
}
```

**错误响应**:

```json
{
  "ok": false,
  "error": "验证码错误",
  "error_code": "CAPTCHA_INVALID"
}
```

---

#### 用户注册

```http
POST /auth/register
Content-Type: application/json
```

**请求体**:

```json
{
  "email": "user@example.com",
  "password": "password123",
  "username": "张三",
  "email_code": "123456",
  "captcha_id": "abc123",  // 可选
  "captcha_code": "ABCD"   // 可选
}
```

**响应示例** (201 Created):

```json
{
  "ok": true,
  "data": {
    "user": {
      "id": 1,
      "uid": "12345678AB",
      "email": "user@example.com",
      "username": "张三",
      "is_active": true,
      "is_verified": true,
      "created_at": "2024-01-19T10:00:00"
    }
  },
  "message": "注册成功"
}
```

**错误响应**:

```json
{
  "ok": false,
  "error": "邮箱已被注册",
  "error_code": "REGISTRATION_FAILED"
}
```

---

#### 用户登录

```http
POST /auth/login
Content-Type: application/json
```

**请求体**:

```json
{
  "email": "user@example.com",
  "password": "password123",
  "captcha_id": "abc123",  // 可选
  "captcha_code": "ABCD"   // 可选
}
```

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "user": {
      "id": 1,
      "uid": "12345678AB",
      "email": "user@example.com",
      "username": "张三"
    },
    "token": "<JWT_TOKEN>"
  },
  "message": "登录成功"
}
```

**注意**: Token 会自动设置到 HttpOnly Cookie 中，前端无需手动处理。

---

#### 用户登出

```http
POST /auth/logout
```

**响应示例**:

```json
{
  "ok": true,
  "message": "登出成功"
}
```

---

#### 获取当前用户信息

```http
GET /auth/me
```

**需要认证**: ✅

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "user": {
      "id": 1,
      "uid": "12345678AB",
      "email": "user@example.com",
      "username": "张三",
      "is_active": true,
      "created_at": "2024-01-19T10:00:00"
    }
  }
}
```

---

#### 验证会话

```http
GET /auth/verify
```

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "authenticated": true,
    "user": {
      "id": 1,
      "uid": "12345678AB",
      "email": "user@example.com",
      "username": "张三"
    }
  }
}
```

---

### 对话管理

#### 获取对话列表

```http
GET /api/conversation/list
```

**需要认证**: ✅

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "conversations": [
      {
        "id": 1,
        "created_at": "2024-01-19T10:00:00",
        "updated_at": "2024-01-19T10:30:00",
        "is_active": true,
        "message_count": 10,
        "last_message": {
          "role": "assistant",
          "content": "这是最后一条消息的预览...",
          "created_at": "2024-01-19T10:30:00"
        }
      }
    ]
  }
}
```

**特性**:
- 按更新时间倒序排列
- 最多返回 50 个对话
- 使用优化的查询避免 N+1 问题
- 预加载最后一条消息

---

#### 获取对话消息

```http
GET /api/conversation/{conversation_id}/messages?page=1&per_page=100
```

**需要认证**: ✅

**查询参数**:

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| per_page | int | 100 | 每页数量（最大 200） |

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "conversation": {
      "id": 1,
      "created_at": "2024-01-19T10:00:00",
      "updated_at": "2024-01-19T10:30:00",
      "is_active": true,
      "message_count": 10
    },
    "messages": [
      {
        "id": 1,
        "role": "user",
        "content": "你好",
        "created_at": "2024-01-19T10:00:00",
        "token_count": 2
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好！有什么我可以帮助你的吗？",
        "created_at": "2024-01-19T10:00:05",
        "token_count": 15
      }
    ],
    "pagination": {
      "page": 1,
      "per_page": 100,
      "has_more": false,
      "total_pages": 1
    }
  }
}
```

**错误响应**:

```json
{
  "ok": false,
  "error": "对话不存在",
  "error_code": "NOT_FOUND"
}
```

---

#### 继续对话

```http
POST /api/conversation/continue
Content-Type: application/json
```

**需要认证**: ✅

**请求体**:

```json
{
  "conversation_id": 1,
  "message": "请介绍一下 Python",
  "max_length": 2048  // 可选，AI 回复最大长度
}
```

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "result": {
      "results": [
        {
          "text": "Python 是一种高级编程语言..."
        }
      ]
    },
    "conversation_id": 1,
    "message_count": 12
  }
}
```

**错误响应**:

```json
{
  "ok": false,
  "error": "AI 服务未启动，请先启动 Kobold API",
  "error_code": "SERVICE_UNAVAILABLE"
}
```

---

### 公共 API

#### 生成 AI 回复

```http
POST /api/generate
Content-Type: application/json
X-API-KEY: your_api_key  // 如果配置了 PUBLIC_API_KEY
```

**请求体**:

```json
{
  "prompt": "你好",
  "user_id": "public_user",  // 或 "web:123" 用于 Web 用户
  "sync": true,  // true=同步，false=异步
  "max_length": 512  // 可选
}
```

**同步响应示例**:

```json
{
  "ok": true,
  "data": {
    "result": {
      "results": [
        {
          "text": "你好！有什么我可以帮助你的吗？"
        }
      ]
    },
    "conversation_id": 1
  }
}
```

**异步响应示例** (202 Accepted):

```json
{
  "ok": true,
  "data": {
    "queued": true
  }
}
```

**特殊命令**:

| 命令 | 说明 |
|------|------|
| `/history` 或 `历史记录` | 获取对话历史 |
| `/new` 或 `新对话` | 创建新对话 |

**历史记录响应**:

```json
{
  "ok": true,
  "data": {
    "history": [
      {
        "conversation_id": 1,
        "message_count": 10,
        "last_message": "最后一条消息...",
        "created_at": "2024-01-19T10:00:00"
      }
    ]
  }
}
```

**新对话响应**:

```json
{
  "ok": true,
  "data": {
    "message": "New conversation created",
    "conversation_id": 2
  }
}
```

---

### 系统状态

#### 健康检查

```http
GET /health
```

**响应示例**:

```json
{
  "status": "ok",
  "redis": {
    "status": "ok",
    "connected": true,
    "error": null
  },
  "database": {
    "status": "ok",
    "connected": true,
    "error": null
  },
  "active_conversations": 42,
  "timestamp": 1705651200.0,
  "response_time_ms": 15.23
}
```

**状态值**:
- `ok`: 所有服务正常
- `degraded`: Redis 不可用但数据库正常
- `error`: 数据库不可用

---

#### 性能指标

```http
GET /metrics
```

**响应示例**:

```json
{
  "timestamp": 1705651200.0,
  "database": {
    "pool_size": 5,
    "checked_in_connections": 3,
    "checked_out_connections": 2,
    "overflow_connections": 0,
    "total_connections": 5,
    "status": "ok"
  },
  "redis": {
    "connected_clients": 10,
    "used_memory_human": "2.5M",
    "used_memory_bytes": 2621440,
    "used_memory_peak_human": "3.2M",
    "total_commands_processed": 15234,
    "keyspace_hits": 12000,
    "keyspace_misses": 3234,
    "hit_rate_percent": 78.75,
    "status": "ok"
  },
  "application": {
    "active_conversations": 42,
    "total_messages": 1523,
    "status": "ok"
  },
  "response_time_ms": 25.67
}
```

---

#### 简单状态检查

```http
GET /status
```

**响应示例**:

```json
{
  "ok": true,
  "data": {
    "status": "ok"
  }
}
```

---

### 微信集成

#### 企业微信回调

```http
GET /wecom/callback?msg_signature=xxx&timestamp=xxx&nonce=xxx&echostr=xxx
POST /wecom/callback
```

用于企业微信服务器验证和消息接收。

---

#### 微信公众号回调

```http
GET /mp/callback?signature=xxx&timestamp=xxx&nonce=xxx&echostr=xxx
POST /mp/callback
```

用于微信公众号服务器验证和消息接收。

---

## 错误码参考

| 错误码 | 说明 |
|--------|------|
| `MISSING_PARAMETER` | 缺少必要参数 |
| `INVALID_PARAMETER` | 参数格式错误 |
| `INVALID_CONTENT_TYPE` | Content-Type 必须是 application/json |
| `MISSING_DATA` | 缺少请求数据 |
| `CAPTCHA_INVALID` | 验证码错误 |
| `EMAIL_SEND_FAILED` | 邮件发送失败 |
| `REGISTRATION_FAILED` | 注册失败 |
| `LOGIN_FAILED` | 登录失败 |
| `UNAUTHORIZED` | 未认证或会话过期 |
| `FORBIDDEN` | 无权访问 |
| `NOT_FOUND` | 资源不存在 |
| `SERVICE_UNAVAILABLE` | AI 服务未启动 |
| `GATEWAY_TIMEOUT` | AI 服务响应超时 |
| `EXTERNAL_SERVICE_ERROR` | 外部服务错误 |
| `INTERNAL_ERROR` | 服务器内部错误 |
| `QUEUE_ERROR` | 任务队列错误 |

## 使用示例

### Python 示例

```python
import requests

# 基础 URL
BASE_URL = "http://localhost:5000"

# 1. 注册用户
response = requests.post(f"{BASE_URL}/auth/register", json={
    "email": "user@example.com",
    "password": "password123",
    "username": "张三",
    "email_code": "123456"
})
print(response.json())

# 2. 登录
session = requests.Session()
response = session.post(f"{BASE_URL}/auth/login", json={
    "email": "user@example.com",
    "password": "password123"
})
print(response.json())

# 3. 获取对话列表
response = session.get(f"{BASE_URL}/api/conversation/list")
print(response.json())

# 4. 继续对话
response = session.post(f"{BASE_URL}/api/conversation/continue", json={
    "conversation_id": 1,
    "message": "你好"
})
print(response.json())

# 5. 登出
response = session.post(f"{BASE_URL}/auth/logout")
print(response.json())
```

### JavaScript 示例

```javascript
const BASE_URL = 'http://localhost:5000';

// 1. 注册用户
async function register() {
  const response = await fetch(`${BASE_URL}/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      email: 'user@example.com',
      password: 'password123',
      username: '张三',
      email_code: '123456'
    })
  });
  const data = await response.json();
  console.log(data);
}

// 2. 登录
async function login() {
  const response = await fetch(`${BASE_URL}/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    credentials: 'include',  // 重要：携带 Cookie
    body: JSON.stringify({
      email: 'user@example.com',
      password: 'password123'
    })
  });
  const data = await response.json();
  console.log(data);
}

// 3. 获取对话列表
async function getConversations() {
  const response = await fetch(`${BASE_URL}/api/conversation/list`, {
    credentials: 'include'  // 重要：携带 Cookie
  });
  const data = await response.json();
  console.log(data);
}

// 4. 继续对话
async function continueConversation() {
  const response = await fetch(`${BASE_URL}/api/conversation/continue`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    credentials: 'include',  // 重要：携带 Cookie
    body: JSON.stringify({
      conversation_id: 1,
      message: '你好'
    })
  });
  const data = await response.json();
  console.log(data);
}

// 5. 登出
async function logout() {
  const response = await fetch(`${BASE_URL}/auth/logout`, {
    method: 'POST',
    credentials: 'include'  // 重要：携带 Cookie
  });
  const data = await response.json();
  console.log(data);
}
```

### cURL 示例

```bash
# 1. 注册用户
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123",
    "username": "张三",
    "email_code": "123456"
  }'

# 2. 登录（保存 Cookie）
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'

# 3. 获取对话列表（使用 Cookie）
curl -X GET http://localhost:5000/api/conversation/list \
  -b cookies.txt

# 4. 继续对话（使用 Cookie）
curl -X POST http://localhost:5000/api/conversation/continue \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "conversation_id": 1,
    "message": "你好"
  }'

# 5. 登出
curl -X POST http://localhost:5000/auth/logout \
  -b cookies.txt
```

## 最佳实践

### 1. 错误处理

始终检查响应中的 `ok` 字段：

```javascript
const response = await fetch('/api/conversation/list', {
  credentials: 'include'
});
const data = await response.json();

if (data.ok) {
  // 处理成功响应
  console.log(data.data);
} else {
  // 处理错误
  console.error(data.error);
  if (data.error_code === 'UNAUTHORIZED') {
    // 重定向到登录页
    window.location.href = '/login';
  }
}
```

### 2. 认证状态检查

在应用启动时检查认证状态：

```javascript
async function checkAuth() {
  const response = await fetch('/auth/verify', {
    credentials: 'include'
  });
  const data = await response.json();
  
  if (data.data.authenticated) {
    // 用户已登录
    return data.data.user;
  } else {
    // 用户未登录
    return null;
  }
}
```

### 3. 请求重试

对于网络错误或超时，实现重试机制：

```javascript
async function fetchWithRetry(url, options, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const response = await fetch(url, options);
      return response;
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
    }
  }
}
```

### 4. 分页加载

对于大量数据，使用分页：

```javascript
async function loadAllMessages(conversationId) {
  let page = 1;
  let allMessages = [];
  let hasMore = true;
  
  while (hasMore) {
    const response = await fetch(
      `/api/conversation/${conversationId}/messages?page=${page}&per_page=100`,
      { credentials: 'include' }
    );
    const data = await response.json();
    
    if (data.ok) {
      allMessages = allMessages.concat(data.data.messages);
      hasMore = data.data.pagination.has_more;
      page++;
    } else {
      break;
    }
  }
  
  return allMessages;
}
```

## 性能优化建议

1. **使用 HTTP/2**: 支持多路复用，减少连接开销
2. **启用 Gzip 压缩**: 减少传输数据量
3. **实现客户端缓存**: 缓存不常变化的数据
4. **使用 WebSocket**: 对于实时对话，考虑使用 WebSocket
5. **批量请求**: 合并多个请求减少往返次数

## 限流和配额

当前版本暂无限流机制，建议客户端实现：

- 请求间隔至少 100ms
- 单个对话最多 1000 条消息
- 单次请求最大 10MB

## 更新日志

### v1.0.0 (2024-01-19)

- ✅ 前后端完全分离
- ✅ 统一 JSON 响应格式
- ✅ 优化数据库查询性能
- ✅ 添加健康检查和性能指标端点
- ✅ 改进错误处理和错误码
- ✅ 支持分页加载消息

## 支持

如有问题或建议，请提交 Issue 或联系开发团队。
