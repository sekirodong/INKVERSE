# Environment Variables Reference

本文件列出当前后端代码实际读取的环境变量。源码以 `app/config.py` 为准。

## Database

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///.../instance/data.db` | SQLAlchemy 数据库连接串。为空时使用项目内 SQLite。 |

## Redis / Celery

| Variable | Default | Description |
|---|---|---|
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接串，同时用于 Celery broker/result backend。 |
| `REDIS_CACHE_TTL` | `86400` | 缓存 TTL，单位秒。 |
| `REDIS_MAX_CONNECTIONS` | `50` | Redis 连接池最大连接数。 |
| `REDIS_SOCKET_TIMEOUT` | `3` | Redis socket 超时秒数。 |
| `REDIS_SOCKET_CONNECT_TIMEOUT` | `3` | Redis 连接超时秒数。 |
| `REDIS_HEALTH_CHECK_INTERVAL` | `30` | Redis 健康检查间隔秒数。 |

## SMTP

| Variable | Default | Description |
|---|---|---|
| `SMTP_HOST` | empty | SMTP 服务器地址。 |
| `SMTP_PORT` | `587` in config, `465` in `auth_service.py` fallback | SMTP 端口。 |
| `SMTP_USER` | empty | SMTP 用户名。 |
| `SMTP_PASS` | empty | SMTP 密码或应用专用密码。 |
| `SMTP_FROM` | empty or `SMTP_USER` fallback | 发件人地址。 |

## Conversation

| Variable | Default | Description |
|---|---|---|
| `CONVERSATION_CONTEXT_WINDOW` | `10` | AI 上下文消息数量。 |
| `CONVERSATION_MAX_HISTORY` | `10` | 会话历史列表数量。 |
| `CONVERSATION_MAX_MESSAGE_LENGTH` | `4000` | 单条消息最大字符数。 |

## CORS

| Variable | Default | Description |
|---|---|---|
| `CORS_ORIGINS` | `http://localhost:3000,http://localhost:5173,http://localhost:8080` | 允许跨域的前端来源，逗号分隔。 |

## AI

| Variable | Default | Description |
|---|---|---|
| `DEEPSEEK_API_KEY` | code default | DeepSeek/OpenAI 兼容 API key。生产环境必须用环境变量覆盖。 |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | DeepSeek/OpenAI 兼容 API base URL。 |

## Payment

| Variable | Default | Description |
|---|---|---|
| `XUNHU_PAY_APPID` | code default | 虎皮椒支付 App ID。 |
| `XUNHU_PAY_KEY` | code default | 虎皮椒支付密钥。 |
| `XUNHU_PAY_GATEWAY` | `https://api.xunhupay.com/payment/do.html` | 支付网关。 |
| `XUNHU_PAY_NOTIFY_URL` | `https://www.astryx.top/api/payment/notify` | 支付异步通知地址。 |
| `XUNHU_PAY_RETURN_URL` | `https://www.astryx.top/recharge` | 支付完成返回地址。 |

## Flask / JWT

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key-change-in-production` | Flask secret key。生产环境必须覆盖。 |
| `FLASK_DEBUG` | `1` | `1` 开启 debug，生产环境应为 `0`。 |
| `JWT_SECRET_KEY` | `SECRET_KEY` | 管理后台 JWT 签名密钥。 |
| `JWT_ACCESS_TOKEN_EXPIRES` | `900` | 管理后台 access token 有效期秒数。 |
| `JWT_REFRESH_TOKEN_EXPIRES` | `604800` | 管理后台 refresh token 有效期秒数。 |

## WeCom / WeChat

| Variable | Default | Description |
|---|---|---|
| `WE_COM_CORP_ID` | empty | 企业微信 Corp ID，`app/config.py` 读取。 |
| `WE_COM_CORP_SECRET` | empty | 企业微信应用 Secret，`app/config.py` 读取。 |
| `WE_COM_AGENT_ID` | empty | 企业微信 Agent ID，`app/config.py` 读取。 |
| `WECOM_CALLBACK_TOKEN` | empty | 企业微信回调 Token，当前未注册回调路由。 |
| `WECOM_ENCODING_AES_KEY` | empty | 企业微信回调 AES Key，当前未注册回调路由。 |
| `WECHAT_CORP_ID` | empty | `app/utils/wecom.py` 读取的旧变量名。 |
| `WECHAT_CORP_SECRET` | empty | `app/utils/wecom.py` 读取的旧变量名。 |
| `WECHAT_AGENT_ID` | `0` | `app/utils/wecom.py` 读取的旧变量名。 |
| `WECHAT_MP_APPID` | empty | 微信公众号 AppID。 |
| `WECHAT_MP_APPSECRET` | empty | 微信公众号 AppSecret。 |
| `WECHAT_MP_TOKEN` | empty | 微信公众号签名 Token。 |
| `WECHAT_MP_AES_KEY` | empty | 微信公众号 AES Key。 |

## Docker-specific

| Variable | Default | Description |
|---|---|---|
| `DB_PORT` | `5433` | `docker-compose.yml` 中 PostgreSQL 暴露到宿主机的端口。 |
| `MODEL_PATH` | `/models` | Docker Compose 中挂载模型目录使用。 |

## Minimal local example

```env
DATABASE_URL=sqlite:///instance/data.db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=change-this-in-production
JWT_SECRET_KEY=change-this-in-production
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
```

## Validation

```bash
cd AstrBot
python -c "from app.config import Config; print(Config.SQLALCHEMY_DATABASE_URI)"
python run.py
curl http://localhost:5000/health
```

生产环境不要提交 `.env`，并确保所有密钥通过环境变量覆盖默认值。