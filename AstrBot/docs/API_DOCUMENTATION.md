# AstrBot Frontend Integration API Documentation

## Overview

本文档记录了AstrBot前端功能集成项目中新增的所有API端点。这些API支持墨币系统、抽签系统和MBTI性格测试系统。

**Base URL**: `/api/metaphysics`

**认证方式**: 大部分端点需要JWT认证，通过`Authorization: Bearer <token>`头部传递。

**响应格式**: 所有API响应遵循统一格式：

```json
{
  "ok": true,
  "data": { ... }
}
```

或错误响应：

```json
{
  "ok": false,
  "error": "错误消息",
  "error_code": "ERROR_CODE"
}
```

---

## 墨币系统 API

### 1. 获取墨币余额

**端点**: `GET /api/metaphysics/ink-coins`

**认证**: 必需

**描述**: 获取当前用户的墨币余额和统计信息

**请求示例**:
```bash
curl -X GET https://api.astrbot.com/api/metaphysics/ink-coins \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "user_id": 123,
    "balance": 150,
    "total_earned": 500,
    "total_spent": 350,
    "updated_at": "2026-01-21T10:30:00Z"
  }
}
```

**字段说明**:
- `balance`: 当前墨币余额
- `total_earned`: 累计获得的墨币总数
- `total_spent`: 累计消费的墨币总数
- `updated_at`: 最后更新时间（ISO 8601格式）

**错误响应**:
- `401 Unauthorized`: 未提供有效的认证令牌

---

### 2. 获取墨币交易记录

**端点**: `GET /api/metaphysics/ink-coins/transactions`

**认证**: 必需

**描述**: 获取用户的墨币交易历史记录，支持分页

**查询参数**:
- `page` (可选): 页码，默认为1
- `per_page` (可选): 每页数量，默认为20，最大100

**请求示例**:
```bash
curl -X GET "https://api.astrbot.com/api/metaphysics/ink-coins/transactions?page=1&per_page=20" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "transactions": [
      {
        "id": 456,
        "amount": 25,
        "type": "earn",
        "reason": "每日抽签奖励",
        "created_at": "2026-01-21T09:00:00Z"
      },
      {
        "id": 455,
        "amount": -10,
        "type": "spend",
        "reason": "购买道具",
        "created_at": "2026-01-20T15:30:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "per_page": 20,
      "total": 45,
      "pages": 3,
      "has_next": true,
      "has_prev": false
    }
  }
}
```

**字段说明**:
- `amount`: 交易金额（正数为获得，负数为消费）
- `type`: 交易类型（`earn`或`spend`）
- `reason`: 交易原因描述

---

## 抽签系统 API

### 3. 获取签到状态

**端点**: `GET /api/metaphysics/checkin-status`

**认证**: 必需

**描述**: 获取用户今日签到状态和待领取墨币

**请求示例**:
```bash
curl -X GET https://api.astrbot.com/api/metaphysics/checkin-status \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "has_checked_in": false,
    "can_draw": true,
    "pending_coins": 0,
    "last_checkin_date": "2026-01-20",
    "total_checkins": 15
  }
}
```

**字段说明**:
- `has_checked_in`: 今日是否已签到
- `can_draw`: 是否可以抽签
- `pending_coins`: 待领取的墨币数量
- `last_checkin_date`: 上次签到日期
- `total_checkins`: 累计签到次数

---

### 4. 抽签

**端点**: `POST /api/metaphysics/omikuji-draw`

**认证**: 必需

**描述**: 执行每日抽签，使用加权随机算法决定运势等级

**请求示例**:
```bash
curl -X POST https://api.astrbot.com/api/metaphysics/omikuji-draw \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "fortune": {
      "title": "锦鲤附体",
      "stars": 5,
      "icon": "🎏",
      "coins": 25,
      "story": {
        "text": "今天的你简直是被宇宙捧在手心里的小宝贝！...",
        "yi": ["哼着歌走路", "买一支冰淇淋"],
        "ji": ["皱着眉头", "低头看手机"]
      },
      "state_key": "super_luck",
      "story_index": 0,
      "date": "2026-01-21"
    }
  }
}
```

**字段说明**:
- `title`: 运势标题
- `stars`: 星级（1-5）
- `icon`: 运势图标emoji
- `coins`: 可获得的墨币数量
- `story.text`: 签文内容
- `story.yi`: 宜做的事情列表
- `story.ji`: 忌做的事情列表

**运势等级权重**:
- 锦鲤附体 (5星): 10%
- 吉星高照 (4星): 25%
- 小确幸 (3星): 35%
- 以静制动 (2星): 20%
- 水逆退散 (1星): 10%

**错误响应**:
```json
{
  "ok": false,
  "error": "今天已经抽过签了，明天再来吧！",
  "error_code": "ALREADY_CHECKED_IN"
}
```

---

### 5. 领取墨币

**端点**: `POST /api/metaphysics/omikuji-claim`

**认证**: 必需

**描述**: 领取抽签获得的墨币奖励

**请求示例**:
```bash
curl -X POST https://api.astrbot.com/api/metaphysics/omikuji-claim \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "claimed_coins": 25,
    "total_coins": 175,
    "message": "成功领取25墨币！"
  }
}
```

**字段说明**:
- `claimed_coins`: 本次领取的墨币数量
- `total_coins`: 领取后的总墨币余额
- `message`: 成功消息

**错误响应**:
```json
{
  "ok": false,
  "error": "没有待领取的墨币",
  "error_code": "CLAIM_FAILED"
}
```

---

### 6. 获取抽签历史

**端点**: `GET /api/metaphysics/fortune-history`

**认证**: 必需

**描述**: 获取用户的抽签历史记录，支持分页

**查询参数**:
- `page` (可选): 页码，默认为1
- `per_page` (可选): 每页数量，默认为30，最大100

**请求示例**:
```bash
curl -X GET "https://api.astrbot.com/api/metaphysics/fortune-history?page=1&per_page=30" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "records": [
      {
        "id": 789,
        "date": "2026-01-21",
        "title": "锦鲤附体",
        "stars": 5,
        "icon": "🎏",
        "coins_earned": 25,
        "story": {
          "text": "今天的你简直是被宇宙捧在手心里的小宝贝！...",
          "yi": ["哼着歌走路", "买一支冰淇淋"],
          "ji": ["皱着眉头", "低头看手机"]
        },
        "created_at": "2026-01-21T09:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "per_page": 30,
      "total": 15,
      "pages": 1,
      "has_next": false,
      "has_prev": false
    }
  }
}
```

---

## MBTI系统 API

### 7. 获取MBTI题目

**端点**: `GET /api/metaphysics/mbti/questions`

**认证**: 不需要

**描述**: 获取MBTI测试的96道题目

**请求示例**:
```bash
curl -X GET https://api.astrbot.com/api/metaphysics/mbti/questions
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "questions": [
      {
        "id": 1,
        "dimension": "EI",
        "question": "在社交场合中，你更倾向于：",
        "option_a": "主动与他人交谈",
        "option_b": "等待他人来找你"
      },
      {
        "id": 2,
        "dimension": "EI",
        "question": "周末你更喜欢：",
        "option_a": "和朋友出去玩",
        "option_b": "独自在家休息"
      }
    ],
    "dimensions": {
      "EI": {
        "dimension": "外向(E) vs 内向(I)",
        "description": "能量来源：从外部世界还是内心世界获得能量"
      },
      "SN": {
        "dimension": "实感(S) vs 直觉(N)",
        "description": "信息获取：关注具体细节还是整体模式"
      },
      "TF": {
        "dimension": "思考(T) vs 情感(F)",
        "description": "决策方式：基于逻辑分析还是价值观和情感"
      },
      "JP": {
        "dimension": "判断(J) vs 知觉(P)",
        "description": "生活方式：喜欢计划和结构还是灵活和自发"
      }
    }
  }
}
```

**字段说明**:
- `questions`: 96道题目数组，每个维度24道题
- `dimension`: 题目所属维度（EI/SN/TF/JP）
- `option_a`: 选项A的描述
- `option_b`: 选项B的描述

---

### 8. 提交MBTI答案

**端点**: `POST /api/metaphysics/mbti/submit`

**认证**: 必需

**描述**: 提交MBTI测试答案，系统会计算结果并保存

**请求体**:
```json
{
  "answers": {
    "1": "A",
    "2": "B",
    "3": "A",
    ...
    "96": "B"
  }
}
```

**请求示例**:
```bash
curl -X POST https://api.astrbot.com/api/metaphysics/mbti/submit \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "answers": {
      "1": "A",
      "2": "B",
      ...
      "96": "A"
    }
  }'
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "personality_type": "INTJ",
    "dimensions": {
      "EI": {
        "score": 8,
        "percentage": 33,
        "tendency": "I"
      },
      "SN": {
        "score": 18,
        "percentage": 75,
        "tendency": "N"
      },
      "TF": {
        "score": 19,
        "percentage": 79,
        "tendency": "T"
      },
      "JP": {
        "score": 20,
        "percentage": 83,
        "tendency": "J"
      }
    },
    "description": "建筑师 - 富有想象力和战略性的思想家，一切皆在计划之中。",
    "analysis": [
      {
        "dimension": "EI",
        "percentage": 33,
        "level": "balanced",
        "interpretation": "你在外向和内向之间保持平衡，能灵活切换。"
      },
      {
        "dimension": "SN",
        "percentage": 75,
        "level": "strong",
        "interpretation": "你明显偏向直觉，善于看到事物的整体模式和未来可能性。"
      },
      {
        "dimension": "TF",
        "percentage": 79,
        "level": "strong",
        "interpretation": "你明显偏向思考，决策时更依赖逻辑分析而非情感。"
      },
      {
        "dimension": "JP",
        "percentage": 83,
        "level": "extreme",
        "interpretation": "你是一个极度偏向判断的人，喜欢计划和结构，追求确定性。"
      }
    ]
  }
}
```

**字段说明**:
- `personality_type`: 16种性格类型之一（如INTJ、ENFP等）
- `dimensions`: 四个维度的详细得分
  - `score`: 该维度第一个字母的得分（0-24）
  - `percentage`: 百分比（0-100）
  - `tendency`: 倾向（E/I, S/N, T/F, J/P）
- `description`: 性格类型描述
- `analysis`: 维度分析数组
  - `level`: 倾向级别（extreme/strong/moderate/balanced）
  - `interpretation`: 解读文本

**维度百分比解读级别**:
- `extreme` (极端倾向): ≥80% 或 ≤20%
- `strong` (明显倾向): 65-79% 或 21-35%
- `moderate` (轻微倾向): 55-64% 或 36-45%
- `balanced` (接近平衡): 45-55%

**错误响应**:
```json
{
  "ok": false,
  "error": "答案不完整，需要96道题的答案，当前只有50道",
  "error_code": "INVALID_MBTI_ANSWERS"
}
```

**验证规则**:
- 必须提供所有96道题的答案
- 题目ID必须在1-96范围内
- 答案必须是'A'或'B'

---

### 9. 获取MBTI结果

**端点**: `GET /api/metaphysics/mbti/result`

**认证**: 必需

**描述**: 获取用户最新的MBTI测试结果

**请求示例**:
```bash
curl -X GET https://api.astrbot.com/api/metaphysics/mbti/result \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**响应示例**:
```json
{
  "ok": true,
  "data": {
    "id": 123,
    "personality_type": "INTJ",
    "dimensions": {
      "EI": {
        "score": 8,
        "percentage": 33,
        "tendency": "I"
      },
      "SN": {
        "score": 18,
        "percentage": 75,
        "tendency": "N"
      },
      "TF": {
        "score": 19,
        "percentage": 79,
        "tendency": "T"
      },
      "JP": {
        "score": 20,
        "percentage": 83,
        "tendency": "J"
      }
    },
    "description": "建筑师 - 富有想象力和战略性的思想家，一切皆在计划之中。",
    "analysis": [...],
    "created_at": "2026-01-21T10:00:00Z",
    "updated_at": "2026-01-21T10:00:00Z"
  }
}
```

**错误响应**:
```json
{
  "ok": false,
  "error": "您还没有进行MBTI测试",
  "error_code": "NO_MBTI_RESULT"
}
```

---

## 错误代码参考

| 错误代码 | HTTP状态码 | 描述 |
|---------|-----------|------|
| `MISSING_PARAMETER` | 400 | 缺少必需参数 |
| `INVALID_PARAMETER` | 400 | 参数格式或值无效 |
| `ALREADY_CHECKED_IN` | 400 | 今日已签到/抽签 |
| `CLAIM_FAILED` | 400 | 领取墨币失败 |
| `INVALID_MBTI_ANSWERS` | 400 | MBTI答案无效 |
| `NO_MBTI_RESULT` | 404 | 未找到MBTI测试结果 |
| `DATA_NOT_FOUND` | 500 | 数据文件不存在 |
| `DATA_FORMAT_ERROR` | 500 | 数据格式错误 |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |
| `UNAUTHORIZED` | 401 | 未授权访问 |

---

## HTTP状态码

所有API遵循标准HTTP状态码语义：

- `200 OK`: 请求成功
- `400 Bad Request`: 客户端请求错误（参数缺失、格式错误等）
- `401 Unauthorized`: 未提供有效的认证令牌
- `404 Not Found`: 请求的资源不存在
- `500 Internal Server Error`: 服务器内部错误

---

## 认证说明

需要认证的端点必须在请求头中包含JWT令牌：

```
Authorization: Bearer <your_jwt_token>
```

JWT令牌通过登录接口获取（详见用户认证API文档）。

令牌过期时间：24小时

---

## 速率限制

为保护服务器资源，API实施以下速率限制：

- 抽签API: 每用户每天1次
- 其他API: 每用户每分钟60次请求

超过限制将返回`429 Too Many Requests`状态码。

---

## 版本历史

### v1.0.0 (2026-01-21)
- 初始版本
- 添加墨币系统API（余额查询、交易记录）
- 添加抽签系统API（签到状态、抽签、领取、历史）
- 添加MBTI系统API（题目获取、答案提交、结果查询）

---

## 联系支持

如有API使用问题，请联系：
- 技术支持邮箱: support@astrbot.com
- 开发者文档: https://docs.astrbot.com
