# Quick Start Guide

本指南用于启动当前 Flask 后端。前端启动请见 `AstrBotUI/vue-app/README.md`。

## 前置要求

- Python 3.10+
- Redis 7+（推荐；不可用时部分能力会降级）
- PostgreSQL 15+ 或 SQLite
- Docker / Docker Compose（使用容器启动时）

## 本地启动

```bash
cd AstrBot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env
flask db upgrade
python run.py
```

默认服务地址：`http://localhost:5000`。

健康检查：

```bash
curl http://localhost:5000/health
```

## Celery Worker

```bash
cd AstrBot
celery -A celery_worker.celery worker --loglevel=info
```

Celery 使用 `REDIS_URL` 作为 broker 和 result backend。

## Docker 启动

```bash
cd AstrBot
cp .env.template .env
docker-compose up -d
docker-compose exec web flask db upgrade
```

`docker-compose.yml` 当前包含：

- `db`：PostgreSQL
- `redis`：Redis
- `web`：Flask API
- `nginx`：反向代理，默认暴露 `8080` 和 `8443`
- `worker`：Celery Worker

通过 Nginx 验证：

```bash
curl http://localhost:8080/health
```

直接进入 Web 容器验证：

```bash
docker-compose exec web flask routes
docker-compose logs -f web
```

## 常用测试命令

```bash
cd AstrBot
python -m pytest tests
python -m pytest tests/admin
python -m pytest tests/test_health.py
```

## 常见问题

### Redis 连接失败

后端会记录警告并以数据库模式运行。需要 Redis 能力时检查：

```bash
redis-cli ping
```

### 数据库连接失败

确认 `DATABASE_URL` 指向可用数据库，然后运行：

```bash
flask db upgrade
```

### 前端无法访问 API

前端开发服务器通过 Vite 代理 `/api`、`/auth` 到 `http://localhost:5000`。确认后端已启动，并检查 `CORS_ORIGINS` 是否包含前端地址。