# Deployment Guide

## 概述

本指南提供 AstrBot 项目的完整部署说明，包括环境配置、Docker 部署、健康检查和故障排除。

## 目录

1. [系统要求](#系统要求)
2. [环境变量配置](#环境变量配置)
3. [Docker 部署](#docker-部署)
4. [健康检查](#健康检查)
5. [监控和日志](#监控和日志)
6. [备份和恢复](#备份和恢复)
7. [故障排除](#故障排除)
8. [安全建议](#安全建议)

***

## 系统要求

### 硬件要求

**最小配置:**

- CPU: 2 核心
- 内存: 4GB RAM
- 存储: 20GB 可用空间

**推荐配置:**

- CPU: 4 核心
- 内存: 8GB RAM
- 存储: 50GB 可用空间 (SSD)

### 软件要求

- Docker 20.10+
- Docker Compose 2.0+
- (可选) Nginx 用于反向代理
- (可选) SSL 证书用于 HTTPS

***

## 环境变量配置

### 1. 创建环境变量文件

复制实际环境模板:

```bash
cp AstrBot/.env.production.example AstrBot/.env
```

### 2. 配置必需的环境变量

编辑 `.env` 文件，配置以下关键变量:

#### 数据库配置

```bash
# PostgreSQL (生产环境推荐)
DATABASE_URL=postgresql://postgres:your_password@db:5432/app_db

# SQLite (开发环境)
# DATABASE_URL=sqlite:///instance/data.db
```

**重要:** 修改默认密码 `123456` 为强密码！

#### Redis 配置

```bash
REDIS_URL=redis://redis:6379/0
REDIS_CACHE_TTL=86400  # 24小时
REDIS_MAX_CONNECTIONS=10
```

#### Flask 配置

```bash
SECRET_KEY=<strong-secret-key>
FLASK_DEBUG=0  # 生产环境必须设置为 0
```

**重要:** 生成强随机密钥:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

#### AI 代理配置

```bash
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

#### 邮件配置 (可选)

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASS=<smtp-password>
SMTP_FROM=noreply@yourdomain.com
```

#### 企业微信配置 (可选)

```bash
WE_COM_CORP_ID=your_corp_id
WE_COM_CORP_SECRET=<wecom-secret>
WE_COM_AGENT_ID=1000002
WECOM_CALLBACK_TOKEN=your_callback_token
WECOM_ENCODING_AES_KEY=your_aes_key
```

#### Public API 配置 (可选)

```bash
PUBLIC_API_KEY=your-api-key-here
```

### 3. 环境变量验证

运行验证脚本检查配置:

```bash
python scripts/verify_config.py
```

***

## Docker 部署

### 1. 准备数据目录

创建数据持久化目录:

```bash
# Windows
mkdir D:\flaskproject_data\postgres
mkdir D:\flaskproject_data\redis
mkdir D:\flaskproject_data\sqlite

# Linux/Mac
mkdir -p /var/lib/astrbot/postgres
mkdir -p /var/lib/astrbot/redis
mkdir -p /var/lib/astrbot/sqlite
```

### 2. 修改 docker-compose.yml

根据您的操作系统修改卷挂载路径:

**Windows:**

```yaml
volumes:
  postgres_data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: D:/flaskproject_data/postgres
```

**Linux/Mac:**

```yaml
volumes:
  postgres_data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: /var/lib/astrbot/postgres
```

### 3. 构建和启动服务

```bash
# 构建镜像
docker-compose build

# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 4. 初始化数据库

```bash
# 进入后端容器 (生产环境容器名可能为 astryx-backend 或根据 docker-compose 定义为 web)
docker exec -it astryx-backend bash
# 或者 docker-compose exec web bash

# 运行完整的数据库迁移操作以同步数据表结构
flask db upgrade

# 退出容器
exit
```

### 5. 验证部署

访问健康检查端点:

```bash
curl http://localhost/health
```

预期响应:

```json
{
  "ok": true,
  "status": "healthy",
  "timestamp": "2026-01-19T12:00:00Z",
  "services": {
    "database": "healthy",
    "redis": "healthy"
  }
}
```

***

## 健康检查

### 健康检查端点

**主健康检查:**

```
GET /health
```

返回系统整体健康状态，包括:

- 数据库连接状态
- Redis 连接状态
- 活跃对话数量
- 时间戳

**传统状态端点:**

```
GET /status
```

简单的存活检查，返回 "OK"。

### Docker 健康检查

Docker Compose 配置了自动健康检查:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

查看健康状态:

```bash
docker-compose ps
```

### 监控脚本

创建监控脚本 `monitor.sh`:

```bash
#!/bin/bash

while true; do
    response=$(curl -s http://localhost/health)
    status=$(echo $response | jq -r '.status')
    
    if [ "$status" != "healthy" ]; then
        echo "[$(date)] ALERT: Service unhealthy - $response"
        # 发送告警通知
    else
        echo "[$(date)] Service healthy"
    fi
    
    sleep 60
done
```

***

## 监控和日志

### 日志查看

**查看所有服务日志:**

```bash
docker-compose logs -f
```

**查看特定服务日志:**

```bash
docker-compose logs -f web
docker-compose logs -f worker
docker-compose logs -f nginx
```

**查看最近 100 行日志:**

```bash
docker-compose logs --tail=100 web
```

### 日志配置

日志配置位于 `app/logging_config.py`:

```python
# 日志级别
- DEBUG: 详细调试信息
- INFO: 一般信息
- WARNING: 警告信息
- ERROR: 错误信息
- CRITICAL: 严重错误
```

**生产环境建议:**

- 设置日志级别为 INFO 或 WARNING
- 配置日志轮转
- 将日志发送到集中式日志系统

### 性能监控

**查看资源使用:**

```bash
docker stats
```

**查看 Redis 信息:**

```bash
docker-compose exec redis redis-cli INFO
```

**查看数据库连接:**

```bash
docker-compose exec db psql -U postgres -d app_db -c "SELECT count(*) FROM pg_stat_activity;"
```

***

## 备份和恢复

### 数据库备份

**PostgreSQL 备份:**

```bash
# 创建备份
docker-compose exec db pg_dump -U postgres app_db > backup_$(date +%Y%m%d_%H%M%S).sql

# 或使用 pg_dumpall 备份所有数据库
docker-compose exec db pg_dumpall -U postgres > backup_all_$(date +%Y%m%d_%H%M%S).sql
```

**SQLite 备份:**

```bash
# 复制数据库文件
cp instance/data.db backup_$(date +%Y%m%d_%H%M%S).db
```

### 数据库恢复

**PostgreSQL 恢复:**

```bash
# 停止应用
docker-compose stop web worker

# 恢复数据库
docker-compose exec -T db psql -U postgres app_db < backup_20260119_120000.sql

# 启动应用
docker-compose start web worker
```

**SQLite 恢复:**

```bash
# 停止应用
docker-compose stop web worker

# 恢复数据库文件
cp backup_20260119_120000.db instance/data.db

# 启动应用
docker-compose start web worker
```

### Redis 备份

Redis 数据会自动持久化到 `redis_data` 卷。

**手动触发保存:**

```bash
docker-compose exec redis redis-cli SAVE
```

### 自动备份脚本

创建 `backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# 创建备份目录
mkdir -p $BACKUP_DIR

# 备份数据库
docker-compose exec -T db pg_dump -U postgres app_db > $BACKUP_DIR/db_$DATE.sql

# 备份 Redis
docker-compose exec redis redis-cli SAVE
cp /var/lib/astrbot/redis/dump.rdb $BACKUP_DIR/redis_$DATE.rdb

# 删除 7 天前的备份
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.rdb" -mtime +7 -delete

echo "Backup completed: $DATE"
```

配置 cron 定时任务:

```bash
# 每天凌晨 2 点执行备份
0 2 * * * /path/to/backup.sh >> /var/log/astrbot_backup.log 2>&1
```

***

## 故障排除

### 常见问题

#### 1. 服务无法启动

**症状:** `docker-compose up` 失败

**解决方案:**

```bash
# 查看详细日志
docker-compose logs

# 检查端口占用
netstat -tulpn | grep :5000
netstat -tulpn | grep :5432
netstat -tulpn | grep :6379

# 清理并重新启动
docker-compose down
docker-compose up -d
```

#### 2. 数据库连接失败

**症状:** "could not connect to server"

**解决方案:**

```bash
# 检查数据库服务状态
docker-compose ps db

# 检查数据库日志
docker-compose logs db

# 验证数据库连接
docker-compose exec db psql -U postgres -d app_db -c "SELECT 1;"

# 检查环境变量
docker-compose exec web env | grep DATABASE_URL
```

#### 3. Redis 连接失败

**症状:** "Error connecting to Redis"

**解决方案:**

```bash
# 检查 Redis 服务状态
docker-compose ps redis

# 测试 Redis 连接
docker-compose exec redis redis-cli PING

# 检查 Redis 日志
docker-compose logs redis
```

#### 4. Celery Worker 不工作

**症状:** 异步任务不执行

**解决方案:**

```bash
# 检查 worker 状态
docker-compose ps worker

# 查看 worker 日志
docker-compose logs worker

# 重启 worker
docker-compose restart worker

# 检查 Celery 队列
docker-compose exec redis redis-cli LLEN celery
```

#### 5. 内存不足

**症状:** 服务频繁重启或 OOM 错误

**解决方案:**

```bash
# 查看内存使用
docker stats

# 限制 Redis 内存
# 在 docker-compose.yml 中已配置:
# command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru

# 增加系统内存或优化配置
```

#### 6. 磁盘空间不足

**症状:** 写入失败或服务崩溃

**解决方案:**

```bash
# 检查磁盘使用
df -h

# 清理 Docker 资源
docker system prune -a

# 清理日志
docker-compose logs --tail=0 > /dev/null

# 清理旧备份
find /path/to/backups -mtime +30 -delete
```

### 调试模式

**启用调试日志:**

```bash
# 修改 .env
FLASK_DEBUG=1

# 重启服务
docker-compose restart web
```

**进入容器调试:**

```bash
# 进入 web 容器
docker-compose exec web bash

# 进入 Python shell
flask shell

# 测试数据库连接
>>> from app.extensions import db
>>> db.session.execute('SELECT 1')

# 测试 Redis 连接
>>> from app.extensions import redis_client
>>> redis_client.ping()
```

***

## 安全建议

### 生产环境检查清单

- [ ] 修改所有默认密码
- [ ] 生成强随机 SECRET\_KEY
- [ ] 禁用 Flask 调试模式 (FLASK\_DEBUG=0)
- [ ] 配置 HTTPS (SSL/TLS)
- [ ] 配置防火墙规则
- [ ] 限制数据库访问 (仅允许应用服务器)
- [ ] 配置 CORS 白名单
- [ ] 实施 API 速率限制
- [ ] 配置安全 Cookie 属性
- [ ] 定期更新依赖包
- [ ] 配置自动备份
- [ ] 实施监控和告警
- [ ] 审查日志配置 (不记录敏感信息)
- [ ] 配置 CSP 头部
- [ ] 实施 CSRF 防护

### HTTPS 配置

**1. 获取 SSL 证书**

使用 Let's Encrypt:

```bash
# 安装 certbot
apt-get install certbot

# 获取证书
certbot certonly --standalone -d yourdomain.com
```

**2. 配置 Nginx**

修改 `nginx.conf`:

```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # ... 其他配置
}

# HTTP 重定向到 HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

**3. 更新 docker-compose.yml**

```yaml
nginx:
  volumes:
    - /etc/letsencrypt/live/yourdomain.com/fullchain.pem:/etc/nginx/ssl/fullchain.pem:ro
    - /etc/letsencrypt/live/yourdomain.com/privkey.pem:/etc/nginx/ssl/privkey.pem:ro
```

### 防火墙配置

**UFW (Ubuntu):**

```bash
# 允许 SSH
ufw allow 22/tcp

# 允许 HTTP/HTTPS
ufw allow 80/tcp
ufw allow 443/tcp

# 拒绝直接访问数据库和 Redis
ufw deny 5432/tcp
ufw deny 6379/tcp

# 启用防火墙
ufw enable
```

***

## 更新和维护

### 应用更新

```bash
# 1. 备份数据
./backup.sh

# 2. 拉取最新代码
git pull origin main

# 3. 重新构建镜像
docker-compose build

# 4. 停止服务
docker-compose down

# 5. 运行完整的数据库迁移 (同步更新远程数据库的新表，防止 500 NoSuchTable 错误)
docker exec astryx-backend flask db upgrade
# 或者如果是 compose：docker-compose exec web flask db upgrade

# 6. 启动服务
docker-compose up -d

# 7. 验证部署
curl http://localhost/health
```

### 依赖更新

```bash
# 更新 Python 依赖
pip install --upgrade -r requirements.txt

# 检查安全漏洞
pip-audit

# 重新构建镜像
docker-compose build
```

### 数据库迁移

```bash
# 创建新迁移
docker-compose exec web flask db migrate -m "描述变更"

# 应用迁移
docker-compose exec web flask db upgrade

# 回滚迁移
docker-compose exec web flask db downgrade
```

***

## 扩展和优化

### 水平扩展

**增加 Worker 数量:**

```yaml
# docker-compose.yml
worker:
  deploy:
    replicas: 3
```

**负载均衡:**

使用 Nginx 或 HAProxy 进行负载均衡:

```nginx
upstream backend {
    server web1:5000;
    server web2:5000;
    server web3:5000;
}
```

### 性能优化

**数据库连接池:**

```python
# config.py
SQLALCHEMY_ENGINE_OPTIONS = {
    'pool_size': 10,
    'pool_recycle': 3600,
    'pool_pre_ping': True
}
```

**Redis 优化:**

```bash
# 增加最大内存
command: redis-server --maxmemory 512mb --maxmemory-policy allkeys-lru
```

**Gunicorn 优化:**

```python
# gunicorn.conf.py
workers = 4  # CPU 核心数 * 2 + 1
worker_class = 'gevent'
worker_connections = 1000
```

***

## 支持和联系

如有问题或需要支持，请:

1. 查看本部署指南
2. 查看 [故障排除](#故障排除) 部分
3. 查看项目文档: `docs/`
4. 提交 Issue 到项目仓库

***

**文档版本**: 1.0
**最后更新**: 2026-01-19
