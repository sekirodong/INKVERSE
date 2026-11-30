# 生产环境部署指南

## 环境配置

### 1. 前端环境变量配置

编辑 `.env.production` 文件，配置生产环境参数：

```bash
# API 基础地址 - 必须修改为实际的生产环境后端地址
VITE_API_BASE_URL=https://api.astryx.com

# 开发模式标志
VITE_DEV_MODE=false

# 应用标题
VITE_APP_TITLE=Astryx - 玄学智能助手

# 应用版本
VITE_APP_VERSION=1.0.0

# 启用生产环境优化
VITE_ENABLE_ANALYTICS=true

# 日志级别 (error, warn, info, debug)
VITE_LOG_LEVEL=error
```

**重要提示**：
- `VITE_API_BASE_URL` 必须修改为实际的生产环境后端 API 地址
- 确保后端地址支持 HTTPS（生产环境强烈建议）
- 如果前后端部署在同一域名下，可以使用相对路径或空字符串

### 2. 后端 CORS 配置

确保后端 Flask 应用的 CORS 配置包含生产环境域名。

编辑 `AstrBot/app/__init__.py`：

```python
CORS(app, 
     origins=[
         "http://localhost:3000",      # 开发环境
         "http://localhost:5173",      # Vite 开发服务器
         "https://astryx.com",         # 生产环境主域名
         "https://www.astryx.com",     # 生产环境 www 域名
     ],
     supports_credentials=True,
     allow_headers=["Content-Type", "Authorization", "X-API-KEY"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
```

### 3. 后端环境变量配置

编辑 `AstrBot/.env` 文件：

```bash
# 数据库配置（生产环境建议使用 PostgreSQL）
DATABASE_URL=postgresql://user:password@host:port/dbname

# Redis 配置
REDIS_URL=redis://redis-host:6379/0

# Flask 配置
FLASK_DEBUG=0
SECRET_KEY=<strong-secret-key>

# SMTP 邮件配置
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=smtp-account@example.com
SMTP_PASS=<smtp-password>
SMTP_FROM=noreply@astryx.com

# AI 代理配置
DEEPSEEK_API_KEY=<deepseek-api-key>
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

## 构建步骤

### 1. 安装依赖

```bash
cd AstrBotUI/vue-app
npm install
```

### 2. 运行测试（可选但推荐）

```bash
npm run test
```

### 3. 构建生产版本

```bash
npm run build
```

构建完成后，生产文件将输出到 `dist` 目录。

### 4. 检查构建产物

```bash
# 查看构建产物大小
ls -lh dist/

# 预览生产版本（本地测试）
npm run preview
```

## 部署方案

### 方案 1: Nginx 静态文件服务器

#### 1.1 安装 Nginx

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install nginx

# CentOS/RHEL
sudo yum install nginx
```

#### 1.2 配置 Nginx

创建配置文件 `/etc/nginx/sites-available/astryx`：

```nginx
server {
    listen 80;
    server_name astryx.com www.astryx.com;
    
    # 重定向到 HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name astryx.com www.astryx.com;
    
    # SSL 证书配置
    ssl_certificate /etc/ssl/certs/astryx.crt;
    ssl_certificate_key /etc/ssl/private/astryx.key;
    
    # SSL 安全配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # 前端静态文件
    root /var/www/astryx/dist;
    index index.html;
    
    # Gzip 压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript 
               application/x-javascript application/xml+rss 
               application/javascript application/json;
    
    # 前端路由支持（SPA）
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # API 代理到后端
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket 支持（如果需要）
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # 认证 API 代理
    location /auth {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

#### 1.3 部署前端文件

```bash
# 创建部署目录
sudo mkdir -p /var/www/astryx

# 复制构建产物
sudo cp -r dist/* /var/www/astryx/

# 设置权限
sudo chown -R www-data:www-data /var/www/astryx
sudo chmod -R 755 /var/www/astryx
```

#### 1.4 启用配置并重启 Nginx

```bash
# 创建符号链接
sudo ln -s /etc/nginx/sites-available/astryx /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

### 方案 2: Docker 容器化部署

#### 2.1 创建 Dockerfile

在 `AstrBotUI/vue-app` 目录创建 `Dockerfile`：

```dockerfile
# 构建阶段
FROM node:18-alpine AS builder

WORKDIR /app

# 复制依赖文件
COPY package*.json ./

# 安装依赖
RUN npm ci

# 复制源代码
COPY . .

# 构建生产版本
RUN npm run build

# 生产阶段
FROM nginx:alpine

# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制 Nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露端口
EXPOSE 80

# 启动 Nginx
CMD ["nginx", "-g", "daemon off;"]
```

#### 2.2 创建 Nginx 配置

创建 `nginx.conf`：

```nginx
server {
    listen 80;
    server_name _;
    
    root /usr/share/nginx/html;
    index index.html;
    
    # Gzip 压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript 
               application/x-javascript application/xml+rss 
               application/javascript application/json;
    
    # SPA 路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

#### 2.3 构建和运行 Docker 容器

```bash
# 构建镜像
docker build -t astryx-frontend:latest .

# 运行容器
docker run -d \
  --name astryx-frontend \
  -p 80:80 \
  astryx-frontend:latest
```

### 方案 3: CDN + 对象存储

适用于高流量场景，将静态文件部署到 CDN。

#### 3.1 上传到对象存储

```bash
# 示例：上传到阿里云 OSS
ossutil cp -r dist/ oss://your-bucket/astryx/ --update
```

#### 3.2 配置 CDN

- 设置 CDN 源站为对象存储地址
- 配置缓存规则
- 配置 HTTPS 证书
- 配置回源规则

## 性能优化建议

### 1. 启用 HTTP/2

确保 Nginx 配置中启用 HTTP/2：

```nginx
listen 443 ssl http2;
```

### 2. 启用 Brotli 压缩（可选）

安装 Nginx Brotli 模块并配置：

```nginx
brotli on;
brotli_comp_level 6;
brotli_types text/plain text/css application/json application/javascript text/xml application/xml;
```

### 3. 配置浏览器缓存

在 Nginx 配置中添加缓存头：

```nginx
# HTML 文件不缓存
location ~* \.html$ {
    expires -1;
    add_header Cache-Control "no-cache, no-store, must-revalidate";
}

# 静态资源长期缓存
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

### 4. 启用 CDN 加速

将静态资源部署到 CDN，加快全球访问速度。

## 监控和日志

### 1. Nginx 访问日志

```bash
# 查看访问日志
tail -f /var/log/nginx/access.log

# 查看错误日志
tail -f /var/log/nginx/error.log
```

### 2. 应用监控

建议集成以下监控工具：

- **Sentry**: 前端错误监控
- **Google Analytics**: 用户行为分析
- **Prometheus + Grafana**: 性能监控

### 3. 日志分析

使用 ELK Stack (Elasticsearch + Logstash + Kibana) 进行日志分析。

## 安全建议

### 1. HTTPS 强制

生产环境必须使用 HTTPS，可以使用 Let's Encrypt 免费证书：

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d astryx.com -d www.astryx.com
```

### 2. 安全头配置

在 Nginx 配置中添加安全头：

```nginx
# 防止点击劫持
add_header X-Frame-Options "SAMEORIGIN" always;

# XSS 保护
add_header X-XSS-Protection "1; mode=block" always;

# 内容类型嗅探保护
add_header X-Content-Type-Options "nosniff" always;

# CSP 策略
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;

# HSTS
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
```

### 3. 限流配置

防止 DDoS 攻击：

```nginx
# 限制请求速率
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;

location /api {
    limit_req zone=api_limit burst=20 nodelay;
    proxy_pass http://localhost:5000;
}
```

## 回滚策略

### 1. 保留旧版本

```bash
# 备份当前版本
sudo cp -r /var/www/astryx /var/www/astryx.backup.$(date +%Y%m%d)

# 部署新版本
sudo cp -r dist/* /var/www/astryx/
```

### 2. 快速回滚

```bash
# 回滚到备份版本
sudo rm -rf /var/www/astryx
sudo cp -r /var/www/astryx.backup.20240119 /var/www/astryx
sudo systemctl reload nginx
```

## 故障排查

### 1. 前端无法访问

- 检查 Nginx 是否运行：`sudo systemctl status nginx`
- 检查端口是否开放：`sudo netstat -tlnp | grep 80`
- 检查防火墙规则：`sudo ufw status`

### 2. API 请求失败

- 检查后端服务是否运行
- 检查 CORS 配置是否正确
- 检查 Nginx 代理配置
- 查看浏览器控制台错误信息

### 3. 静态资源 404

- 检查文件路径是否正确
- 检查文件权限
- 检查 Nginx 配置中的 root 路径

## 联系支持

如有问题，请联系技术支持团队。
