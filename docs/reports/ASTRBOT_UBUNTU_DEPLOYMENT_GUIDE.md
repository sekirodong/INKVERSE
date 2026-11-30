# AstrBot Ubuntu + Docker 完整部署指南

> 适用环境：**Ubuntu** 服务器，采用 Docker 容器化部署。
> 本指南结合了 AstrBot 的实际架构（如 `fast_deploy.py` 脚本、SQLite 数据库、Nginx 等），请按序严格执行。

---

## 一、服务器环境准备

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装必要工具
sudo apt install -y curl git unzip vim ufw

# 安装 Docker（官方推荐方式）
curl -fsSL https://get.docker.com | sh

# 安装 docker compose 插件（V2 版本）
sudo apt install -y docker-compose-plugin

# 将当前用户加入 docker 组，避免每次都要 sudo
sudo usermod -aG docker $USER
newgrp docker

# 验证
docker --version
docker compose version
```

---

## 二、配置防火墙

```bash
sudo ufw allow 22      # SSH
sudo ufw allow 80      # HTTP
sudo ufw allow 443     # HTTPS
sudo ufw enable
sudo ufw status
```

---

## 三、构建前端并上传代码

项目采用前后台分离架构，提供了专门的 `fast_deploy.py` 工具来进行一键自动化打包压缩并推送到云服务器。

### 1. 构建前端静态文件（关键步骤）
在**本地开发环境**构建前端 `dist` 产物，确保打包出最新版本以供上传。

```bash
# 本地执行
cd AstrBotUI/vue-app
npm install
npm run build
# 产物将生成在 AstrBotUI/vue-app/dist/
```

### 2. 使用脚本一键上传
在项目根目录（`d:\AI\AI\AstrBot`）检查 `deploy_config.py`，确认你的 `SERVER_HOST`、`SERVER_PASSWORD`。然后执行本地上传指令。

```bash
# 执行本地一键打包与发布推送（会自动利用 ssh 将内容上传到服务器并解压到 /opt/astryx）
python fast_deploy.py --env production
```
该脚本会自动：
- 排除不需要的文件（`node_modules`）
- 把后端代码和刚才 build 的前端 `dist` 同步并替换到服务器的 `/opt/astryx`
- 在云服务器触发 `docker compose build` 和 `up`

---

## 四、配置环境变量（最关键，最容易出 bug 的地方）

在服务器环境中的部署目录 `/opt/astryx` 下修改配置 `.env` 文件。

```bash
# 通过 ssh 登录进入你的服务器
ssh root@你的服务器IP
cd /opt/astryx
cp AstrBot/.env.production.example AstrBot/.env
vim AstrBot/.env
```

按以下模板填写，**每一项都不能留空**：

```ini
# === Flask 核心 ===
FLASK_ENV=production
FLASK_DEBUG=0
SECRET_KEY=<strong-secret-key>

# === 数据库 ===
# AstrBot 默认采用自带的 SQLite 数据库，无须配置额外的外部 PostgreSQL。
# 以下是默认使用的 SQLite 配置。如果使用 PG 则替换为 postgresql 链接。
DATABASE_URL=sqlite:////app/instance/data.db

# === Redis ===
REDIS_URL=redis://redis:6379/0

# === DeepSeek AI ===
DEEPSEEK_API_KEY=sk-REDACTED
DEEPSEEK_BASE_URL=https://api.deepseek.com

# === 邮件 SMTP ===
SMTP_HOST=smtp.qq.com
SMTP_PORT=465
SMTP_USER=<smtp-account@example.com>
SMTP_PASS=<smtp-password>
SMTP_FROM=<smtp-account@example.com>

# === CORS 允许的前端域名 ===
CORS_ORIGINS=https://astryx.top,https://www.astryx.top

# === 企业微信 ===
WECOM_CORP_ID=ww6670b5a7cd25f8c2
WECOM_CORP_SECRET=<wecom-secret>
WECOM_AGENT_ID=1000002
```

---

## 五、检查 docker-compose.deploy.yml

确保位于 `/opt/astryx/docker-compose.deploy.yml` 中的配置符合生产要求。容易出错的地方：

**1. 数据库数据卷路径**
Windows 格式不能出现在云服务器端！如果采用 Postgres，必须是 `postgres_data:/var/lib/postgresql/data`。但由于 AstrBot 主要采用 SQLite，确保：
```yaml
volumes:
  - ./instance:/app/instance
```
已经挂载在 `web` 服务中持久化存放 `app.db`。

**2. 前端 dist 目录挂载**
Nginx 需要读取刚刚上传的前端产物：
```yaml
nginx:
  volumes:
    - ./frontend-dist:/usr/share/nginx/html:ro
    - ./nginx.conf:/etc/nginx/nginx.conf:ro
    - ./ssl:/etc/nginx/ssl:ro          # HTTPS SSL证书目录
```

---

## 六、SSL 证书配置

```bash
# 安装 certbot
sudo apt install -y certbot

# 申请证书（先暂停nginx，用standalone模式）
sudo certbot certonly --standalone -d astryx.top -d www.astryx.top

# 证书路径
# /etc/letsencrypt/live/astryx.top/fullchain.pem
# /etc/letsencrypt/live/astryx.top/privkey.pem

# 把证书复制到项目中挂载的 ssl 目录
mkdir -p /opt/astryx/ssl
cp /etc/letsencrypt/live/astryx.top/fullchain.pem /opt/astryx/ssl/
cp /etc/letsencrypt/live/astryx.top/privkey.pem /opt/astryx/ssl/
```

---

## 七、启动部署与核心数据库迁移

如果是**第一次启动**，必须要执行数据库迁移操作创建表结构。

```bash
cd /opt/astryx

# 1. 确保构建与后台启动（fast_deploy会自动启动，或者可以手动）
docker compose -f docker-compose.deploy.yml up -d --build

# 2. 查看启动日志（确认没有报错）
docker compose -f docker-compose.deploy.yml logs -f --tail=50

# 3. 🚨执行数据库迁移（首次部署或发生 500 NoSuchTable 错误时必须执行）
# 我们后端的容器名通常为 astryx-backend 或 web
docker exec astryx-backend flask db upgrade

# 4. 🔎校验数据库迁移结果
# 方法A：查看当前的迁移版本与状态，如果看到 (head) 说明已是最新
docker exec astryx-backend flask db current
# 方法B：直接通过 Python 终端命令查看所有建好的表是否存在（如查看 email_verifications 等新表）
docker exec -it astryx-backend python -c "import sqlite3; print([t[0] for t in sqlite3.connect('instance/data.db').execute('SELECT name FROM sqlite_master WHERE type=\'table\';').fetchall()])"

# 5. 验证所有容器状态
docker compose ps
```

所有容器应显示 `Up` 或 `healthy` 状态。

---

## 八、常见 Bug 及预防

| 场景 | 可能的错误 | 解决方法 |
|------|-----------|---------|
| 首次启动 | `OperationalError: no such table: email_verifications` | 忘记在容器启动后执行 `flask db upgrade` 初始化表结构。 |
| 登录错误 | `500 INTERNAL SERVER ERROR` | `fast_deploy.py` 推送后未及时更新表。执行 `flask db upgrade`。 |
| Redis | `WRONGTYPE Operation` | 清空 Redis：`docker exec astryx-redis redis-cli FLUSHDB` |
| Nginx | `502 Bad Gateway` | 后端容器（web/astryx-backend）没启动，查看日志排查。 |
| 前端 | 页面空白或 404 | `dist` 静态资源目录没有挂载到容器中，检查 `npm run build` 和 `nginx.conf` 路由配置。 |
| DeepSeek SSE | 流式输出超时截断 | `nginx.conf` 必须配置 `proxy_read_timeout 120s;`，Gunicorn Timeout 也需要扩展至 >30s。 |

针对**启动顺序**问题，已经在 `docker-compose.deploy.yml` 内采用 `depends_on` 并且包含 `healthcheck` 测试了。

---

## 九、部署后验证

```bash
# 检查健康端点
curl https://astryx.top/api/health

# 预期返回
# {"status": "healthy", "redis": "ok", "database": "ok"}

# 查看实时后端日志
docker compose logs -f web

# 进入后端容器内调试
docker exec -it astryx-backend bash
```

---

## 十、日常运维命令

```bash
# 更新代码后，使用开发机的 python fast_deploy.py 一键推送，服务器它会自动 reload。

# 若只需要重启服务端：
cd /opt/astryx
docker compose -f docker-compose.deploy.yml restart web

# 查看 SQLite 数据库数据：
docker exec -it astryx-backend python -m sqlite3 instance/app.db "SELECT * FROM users;"

# 设置自动续签 SSL（加入 crontab）
echo "0 3 * * 0 certbot renew --quiet && cp /etc/letsencrypt/live/astryx.top/*.pem /opt/astryx/ssl/ && docker compose -f docker-compose.deploy.yml restart nginx" | crontab -
```

掌握了**定期编译前端并在本地推送 `fast_deploy`**、以及服务侧触发 **`docker exec astryx-backend flask db upgrade` 同步架构表** 这两大关键路径，部署过程将十分顺畅！
