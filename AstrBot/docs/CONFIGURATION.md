# Configuration Guide

本文档说明当前后端配置。配置源码位于 `app/config.py`，应用启动时会加载项目根目录的 `.env`。

## 环境模板

当前仓库中存在的环境模板：

- `.env.template`：后端基础模板。
- `.env.admin.example`：管理后台相关示例。
- `.env.production.example`：生产环境示例。

初始化本地环境：

```bash
cd AstrBot
cp .env.template .env
```

## 数据库

变量：`DATABASE_URL`

默认值为 SQLite 数据库：`AstrBot/instance/data.db`。如果设置了 `DATABASE_URL`，后端会使用该连接串。

常见示例：

```env
DATABASE_URL=sqlite:///instance/data.db
DATABASE_URL=postgresql://postgres:123456@localhost:5432/app_db
DATABASE_URL=postgresql://postgres:123456@db:5432/app_db
```

迁移命令：

```bash
flask db upgrade
```

迁移文件位于 `migrations/versions/`。

## Redis 与 Celery

Redis 用于缓存、会话和 Celery：

```env
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=86400
REDIS_MAX_CONNECTIONS=50
REDIS_SOCKET_TIMEOUT=3
REDIS_SOCKET_CONNECT_TIMEOUT=3
REDIS_HEALTH_CHECK_INTERVAL=30
```

`CELERY_BROKER_URL` 和 `CELERY_RESULT_BACKEND` 当前都来自 `REDIS_URL`。

Redis 初始化失败时，应用会记录 warning，并以数据库模式运行。

## CORS

```env
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:8080
```

前端开发默认端口：

- 桌面端：`http://localhost:5173`
- 移动端：`http://localhost:5174`

如移动端开发需要跨域访问，请将 `http://localhost:5174` 加入 `CORS_ORIGINS`。

## 用户认证与 JWT

用户端认证使用会话 token，并同时返回 token 与设置 `session_token` HttpOnly Cookie。管理后台使用 JWT Bearer token。

相关变量：

```env
SECRET_KEY=<strong-secret-key>
JWT_SECRET_KEY=<strong-jwt-secret>
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=604800
```

生产环境必须替换默认密钥，并启用 HTTPS。

## 邮件服务

用户注册和邮箱验证码使用 SMTP：

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=account@example.com
SMTP_PASS=<smtp-password-or-app-token>
SMTP_FROM=account@example.com
```

## AI 代理

当前主要 AI 代理使用 DeepSeek/OpenAI 兼容接口：

```env
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

相关代码：

- `app/utils/ai_proxy.py`
- `app/routes/ai_routes.py`
- `app/routes/metaphysics.py`
- `app/services/dual_brain_ai_service.py`

## 支付配置

支付路由使用虎皮椒配置：

```env
XUNHU_PAY_APPID=your-appid
XUNHU_PAY_KEY=your-key
XUNHU_PAY_GATEWAY=https://api.xunhupay.com/payment/do.html
XUNHU_PAY_NOTIFY_URL=https://your-domain/api/payment/notify
XUNHU_PAY_RETURN_URL=https://your-domain/recharge
```

## 企业微信 / 微信公众号

`app/config.py` 当前读取企业微信变量：

```env
WE_COM_CORP_ID=<wecom-corp-id>
WE_COM_CORP_SECRET=<wecom-secret>
WE_COM_AGENT_ID=<wecom-agent-id>
WECOM_CALLBACK_TOKEN=<wecom-callback-token>
WECOM_ENCODING_AES_KEY=<wecom-aes-key>
```

`app/utils/wecom.py` 还读取旧变量名：

```env
WECHAT_CORP_ID=<wechat-corp-id>
WECHAT_CORP_SECRET=<wechat-secret>
WECHAT_AGENT_ID=<wechat-agent-id>
```

公众号工具读取：

```env
WECHAT_MP_APPID=
WECHAT_MP_APPSECRET=
WECHAT_MP_TOKEN=
WECHAT_MP_AES_KEY=
```

当前已注册路由中未提供 `/wechat/callback` 回调接口；企业微信文档仅作为配置参考。

## Docker Compose

```bash
cd AstrBot
docker-compose up -d
docker-compose exec web flask db upgrade
docker-compose logs -f web
```

`docker-compose.yml` 服务：

- `db`：PostgreSQL 15
- `redis`：Redis 7
- `web`：Flask API
- `nginx`：反向代理，暴露 `8080:80` 和 `8443:443`
- `worker`：Celery Worker

## 生产检查清单

- 设置强 `SECRET_KEY` 和 `JWT_SECRET_KEY`。
- 设置真实 `DATABASE_URL` 和 `REDIS_URL`。
- 设置生产 `CORS_ORIGINS`。
- 设置 `FLASK_DEBUG=0`。
- 配置 HTTPS。
- 替换支付、邮件、AI API 密钥。
- 执行 `flask db upgrade`。
- 运行健康检查和核心测试。