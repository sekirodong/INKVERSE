# 手动HTTPS配置指南

由于自动配置遇到SSH连接问题，请按照以下步骤手动配置HTTPS。

## 1. 登录到服务器

```bash
ssh root@<server-ip>
# 输入密码
```

## 2. 创建SSL证书目录

```bash
# 创建SSL证书目录
mkdir -p /opt/astryx/ssl
chmod 755 /opt/astryx/ssl
cd /opt/astryx/ssl
```

## 3. 上传SSL证书文件

您需要将本地的SSL证书文件上传到服务器。有两种方法：

### 方法1：使用scp命令（从您的本地机器执行）

```bash
# 在您的本地机器上执行（Windows PowerShell或CMD）
scp d:\AI\AI\AstrBot\23900282_www.astryx.top_nginx\www.astryx.top.key root@<server-ip>:/opt/astryx/ssl/
scp d:\AI\AI\AstrBot\23900282_www.astryx.top_nginx\www.astryx.top.pem root@<server-ip>:/opt/astryx/ssl/
```

### 方法2：手动创建文件（在服务器上执行）

如果您无法使用scp，可以在服务器上手动创建这些文件：

```bash
# 在服务器上创建私钥文件
cat > /opt/astryx/ssl/www.astryx.top.key << 'EOF'
-----BEGIN PRIVATE KEY-----
[这里粘贴您的私钥内容]
-----END PRIVATE KEY-----
EOF

# 在服务器上创建证书文件
cat > /opt/astryx/ssl/www.astryx.top.pem << 'EOF'
-----BEGIN CERTIFICATE-----
[这里粘贴您的证书内容]
-----END CERTIFICATE-----
EOF
```

## 4. 设置文件权限

```bash
# 设置SSL证书文件权限
chmod 600 /opt/astryx/ssl/www.astryx.top.key
chmod 644 /opt/astryx/ssl/www.astryx.top.pem
chown -R root:root /opt/astryx/ssl

# 验证文件
ls -la /opt/astryx/ssl/
```

## 5. 更新Nginx配置

```bash
# 备份当前的Nginx配置
cp /opt/astryx/AstrBotUI/vue-app/nginx.conf /opt/astryx/AstrBotUI/vue-app/nginx.conf.backup

# 创建新的支持HTTPS的Nginx配置
cat > /opt/astryx/AstrBotUI/vue-app/nginx.conf << 'EOF'
# HTTP重定向到HTTPS
server {
    listen 80;
    server_name www.astryx.top astryx.top;
    
    # 重定向所有HTTP请求到HTTPS
    return 301 https://www.astryx.top$request_uri;
}

# HTTPS服务器配置
server {
    listen 443 ssl http2;
    server_name www.astryx.top astryx.top;
    
    # SSL证书配置
    ssl_certificate /opt/astryx/ssl/www.astryx.top.pem;
    ssl_certificate_key /opt/astryx/ssl/www.astryx.top.key;
    
    # SSL优化配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # 安全头
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload";
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    
    root /usr/share/nginx/html;
    index index.html index.htm;

    # 启用gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;

    # 处理前端路由
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 静态文件缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # API代理到后端
    location /api/ {
        proxy_pass http://backend:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 代理超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # 健康检查
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
    
    # 禁止访问隐藏文件
    location ~ /\. {
        deny all;
        access_log off;
        log_not_found off;
    }
}
EOF

# 验证配置文件
cat /opt/astryx/AstrBotUI/vue-app/nginx.conf | head -30
```

## 6. 测试Nginx配置

```bash
# 测试Nginx配置
docker exec astryx-frontend nginx -t

# 如果测试成功，您应该看到类似这样的输出：
# nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
# nginx: configuration file /etc/nginx/nginx.conf test is successful
```

## 7. 重启前端容器

```bash
# 重新构建前端镜像
cd /opt/astryx
docker compose -f docker-compose.deploy.yml build frontend --no-cache

# 重启前端容器
docker compose -f docker-compose.deploy.yml down frontend
docker compose -f docker-compose.deploy.yml up -d frontend

# 等待容器启动
sleep 10

# 检查容器状态
docker ps --filter "name=astryx-frontend" --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"

# 检查端口监听
netstat -tulpn | grep -E ':80|:443' || ss -tulpn | grep -E ':80|:443'
```

## 8. 测试HTTPS访问

```bash
# 测试HTTPS访问
curl -s -o /dev/null -w "HTTPS状态码: %{http_code}\n响应时间: %{time_total}s\n" https://www.astryx.top

# 测试HTTP重定向
curl -s -o /dev/null -w "HTTP状态码: %{http_code}\n重定向地址: %{redirect_url}\n" http://www.astryx.top

# 测试SSL证书
curl -s -o /dev/null -w "SSL验证结果: %{ssl_verify_result}\n" https://www.astryx.top

# 详细测试
curl -v https://www.astryx.top 2>&1 | head -20
```

## 9. 检查Nginx日志

```bash
# 查看Nginx访问日志
docker exec astryx-frontend tail -10 /var/log/nginx/access.log

# 查看Nginx错误日志
docker exec astryx-frontend tail -10 /var/log/nginx/error.log

# 查看容器日志
docker logs astryx-frontend --tail 20
```

## 10. 故障排除

如果HTTPS仍然无法访问，请检查以下问题：

### 问题1：端口443未开放
```bash
# 检查防火墙
ufw status
# 或
firewall-cmd --list-all

# 如果需要开放端口
ufw allow 443/tcp
ufw reload
```

### 问题2：SSL证书问题
```bash
# 检查证书文件
openssl x509 -in /opt/astryx/ssl/www.astryx.top.pem -noout -text | head -20

# 检查私钥文件
openssl rsa -in /opt/astryx/ssl/www.astryx.top.key -check -noout

# 测试SSL连接
openssl s_client -connect www.astryx.top:443 -servername www.astryx.top < /dev/null | openssl x509 -noout -dates
```

### 问题3：域名解析问题
```bash
# 检查DNS解析
nslookup www.astryx.top
# 或
dig www.astryx.top +short

# 检查hosts文件
grep www.astryx.top /etc/hosts
```

## 11. 验证配置

完成所有步骤后，请访问以下地址验证配置：

1. **HTTPS访问**: https://www.astryx.top
2. **HTTP重定向**: http://www.astryx.top (应该自动重定向到HTTPS)
3. **API代理**: https://www.astryx.top/api/status

## 12. 回滚步骤

如果配置出现问题，可以回滚到之前的配置：

```bash
# 恢复Nginx配置
cp /opt/astryx/AstrBotUI/vue-app/nginx.conf.backup /opt/astryx/AstrBotUI/vue-app/nginx.conf

# 重启前端容器
cd /opt/astryx
docker compose -f docker-compose.deploy.yml restart frontend
```

## 总结

按照以上步骤操作后，您的网站应该可以通过HTTPS访问。如果遇到任何问题，请检查Nginx日志和容器日志来诊断问题。

**重要提示**: 确保您的SSL证书文件内容正确，并且文件权限设置正确（私钥文件600，证书文件644）。