# AstrBot 后端

AstrBot 后端是墨见浮生项目的 Flask API 服务，负责用户认证、会话存储、AI 代理、玄学工具、通知、墨币、支付和管理后台 API。

## 技术栈

- Python 3.10+
- Flask 3.x
- Flask-SQLAlchemy / SQLAlchemy
- Flask-Migrate / Alembic
- Flask-JWT-Extended
- Redis
- Celery
- PostgreSQL 或 SQLite
- pytest / hypothesis
- Docker / Docker Compose / Nginx / Gunicorn

## 入口与初始化

应用入口：

- `run.py`：本地启动入口，调用 `app.create_app()`。
- `app/__init__.py`：应用工厂 `create_app()`。
- `celery_worker.py`：Celery Worker 入口。

`create_app()` 当前负责：

1. 读取 `app/config.py` 中的 `Config`。
2. 初始化 `db`、`migrate`、`jwt`。
3. 配置 CORS。
4. 初始化 Redis，失败时降级为数据库模式。
5. 注册用户端蓝图和管理后台蓝图。
6. 注册全局错误处理和 JWT 回调。

## 当前代码结构

```text
AstrBot/
├── app/
│   ├── __init__.py               # Flask app factory
│   ├── config.py                 # 环境变量配置
│   ├── extensions.py             # db / migrate / jwt / Redis 容器
│   ├── logging_config.py         # 日志配置
│   ├── routes/                   # 用户端 API
│   ├── services/                 # 用户端业务服务
│   ├── repositories/             # 会话与消息数据访问
│   ├── models/                   # 用户端数据模型
│   ├── utils/                    # 响应、鉴权、AI 代理、缓存 key 等工具
│   └── admin/                    # 管理后台后端模块
├── migrations/versions/          # Alembic 迁移版本
├── tests/                        # 测试套件
├── docs/                         # 后端长期文档
├── run.py
├── celery_worker.py
├── requirements.txt
├── requirements-base.txt
├── docker-compose.yml
├── docker-compose.override.yml
├── nginx.conf
└── gunicorn_config.py
```

## 用户端 API 模块

当前注册的用户端路由模块包括：

- `app/routes/status.py`
- `app/routes/auth.py`
- `app/routes/conversation.py`
- `app/routes/metaphysics.py`
- `app/routes/tarot.py`
- `app/routes/fortune.py`
- `app/routes/tarot_session.py`
- `app/routes/soul_report.py`
- `app/routes/peach_blossom.py`
- `app/routes/ai_routes.py`
- `app/routes/notification.py`
- `app/routes/ink_coin.py`
- `app/routes/payment.py`
- `app/routes/tarot_history_routes.py`

主要能力：

- 用户注册、登录、邮箱验证码、图形验证码、会话校验。
- 会话和消息存储。
- MBTI、八字、塔罗、生命灵数、运势、桃花匹配、灵魂报告等功能接口。
- 通知中心、墨币余额与交易、支付回调和塔罗历史。
- DeepSeek/OpenAI 兼容 AI 代理。

## 管理后台 API 模块

管理后台位于 `app/admin/`，通过 `/api/admin` 前缀提供：

- `auth.py`：管理员认证、刷新、登出、当前用户。
- `users.py`：用户管理与墨币调整。
- `roles.py`：角色管理。
- `permissions.py`：权限管理。
- `dictionary.py`：字典管理。
- `audit.py`：审计日志。
- `divination.py`：占卜内容与订单管理。
- `matching.py`：匹配资料审核和算法配置。
- `announcement.py`：系统公告管理。

## 数据模型

用户端模型：

- `User`
- `Conversation`
- `Message`
- `InkCoinAccount` / `InkCoinTransaction`
- `FortuneRecord`
- `MBTIResult`
- `PeachBlossomProfile`
- `SoulReport`
- `SystemAnnouncement`
- `PaymentOrder`
- `TarotHistory`

管理端模型：

- `AdminUser`
- `Role`
- `Permission`
- `Dictionary`
- `AuditLog`

## 配置与环境文件

配置类位于 `app/config.py`。当前仓库中存在的环境模板：

- `.env.template`
- `.env.admin.example`
- `.env.production.example`

常用变量见 `docs/ENVIRONMENT_VARIABLES.md`。实际运行时 `app/__init__.py` 会读取项目根目录的 `.env`。

## 本地开发

```bash
cd AstrBot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask db upgrade
python run.py
```

Celery Worker：

```bash
cd AstrBot
celery -A celery_worker.celery worker --loglevel=info
```

## Docker 启动

```bash
cd AstrBot
cp .env.template .env
docker-compose up -d
docker-compose exec web flask db upgrade
curl http://localhost:8080/health
```

`docker-compose.yml` 当前包含 `db`、`redis`、`web`、`nginx` 和 `worker` 服务。

## 测试

```bash
cd AstrBot
python -m pytest tests
```

测试目录包括用户端 API、服务、模型、缓存、性能基准、属性测试，以及 `tests/admin/` 下的管理后台认证、RBAC、字典、审计、占卜和匹配测试。

## 文档

长期维护文档位于 `docs/`：

- `docs/README.md`
- `docs/QUICK_START.md`
- `docs/CONFIGURATION.md`
- `docs/ENVIRONMENT_VARIABLES.md`
- `docs/WECOM_DEPLOYMENT_GUIDE.md`
- `docs/API.md`
- `docs/API_DOCUMENTATION.md`
- `docs/USER_GUIDE.md`
- `docs/MONITORING_GUIDE.md`

阶段性优化报告、最终报告、完成总结和旧架构计划不再作为当前事实来源。