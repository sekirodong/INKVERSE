# SSL 证书配置说明

## 📋 概述

此目录用于存放 `astryx.top` 域名的 SSL 证书文件。

## 🔐 所需文件

将以下文件放在此目录：

```
ssl/
├── astryx.top.crt    # SSL 证书文件
├── astryx.top.key    # SSL 私钥文件
└── README.md         # 本说明文件
```

## 📝 获取 SSL 证书

### 方法 1: 使用 Let's Encrypt（推荐，免费）

1. **安装 Certbot**
   ```bash
   # Windows (使用 Chocolatey)
   choco install certbot
   
   # Linux
   sudo apt-get install certbot
   ```

2. **获取证书**
   ```bash
   certbot certonly --standalone -d astryx.top -d www.astryx.top
   ```

3. **复制证书到项目**
   ```bash
   # Linux
   sudo cp /etc/letsencrypt/live/astryx.top/fullchain.pem ./ssl/astryx.top.crt
   sudo cp /etc/letsencrypt/live/astryx.top/privkey.pem ./ssl/astryx.top.key
   
   # 修改权限
   sudo chmod 644 ./ssl/astryx.top.crt
   sudo chmod 600 ./ssl/astryx.top.key
   ```

### 方法 2: 使用云服务商证书

如果你的域名托管在云服务商（阿里云、腾讯云等），可以：

1. 在云服务商控制台申请免费 SSL 证书
2. 下载证书文件（选择 Nginx 格式）
3. 将证书文件重命名并放入此目录：
   - `xxx.pem` → `astryx.top.crt`
   - `xxx.key` → `astryx.top.key`

### 方法 3: 自签名证书（仅用于测试）

⚠️ **警告**: 自签名证书会在浏览器中显示安全警告，仅用于开发测试！

```bash
# 生成自签名证书（有效期 365 天）
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/astryx.top.key \
  -out ssl/astryx.top.crt \
  -subj "/C=CN/ST=Beijing/L=Beijing/O=Astryx/CN=astryx.top"
```

或使用 PowerShell 脚本：
```powershell
.\generate_self_signed_cert.ps1
```

## 🔒 证书文件权限

确保证书文件权限正确：

```bash
# Linux/Mac
chmod 644 ssl/astryx.top.crt
chmod 600 ssl/astryx.top.key

# Windows
# 右键 → 属性 → 安全 → 确保只有管理员和系统有访问权限
```

## 🔄 证书更新

Let's Encrypt 证书有效期为 90 天，需要定期更新：

```bash
# 更新证书
certbot renew

# 复制新证书
sudo cp /etc/letsencrypt/live/astryx.top/fullchain.pem ./ssl/astryx.top.crt
sudo cp /etc/letsencrypt/live/astryx.top/privkey.pem ./ssl/astryx.top.key

# 重启 Nginx
docker-compose restart nginx
```

## ✅ 验证证书

```bash
# 检查证书信息
openssl x509 -in ssl/astryx.top.crt -text -noout

# 检查证书有效期
openssl x509 -in ssl/astryx.top.crt -noout -dates

# 验证证书和私钥匹配
openssl x509 -noout -modulus -in ssl/astryx.top.crt | openssl md5
openssl rsa -noout -modulus -in ssl/astryx.top.key | openssl md5
# 两个 MD5 值应该相同
```

## 🌐 DNS 配置

确保域名 DNS 记录指向你的服务器：

```
类型    主机记录    记录值
A       @          你的服务器IP
A       www        你的服务器IP
```

## 🚀 启动服务

配置好证书后，启动服务：

```powershell
# 启动所有服务（包括 Nginx）
docker-compose up -d

# 或使用启动脚本
.\start_all.ps1
```

## 🔍 故障排查

### 证书文件不存在
```
Error: cannot load certificate
```
**解决**: 确保证书文件存在且路径正确

### 证书权限错误
```
Error: Permission denied
```
**解决**: 检查文件权限，确保 Docker 可以读取

### 证书过期
```
Error: certificate has expired
```
**解决**: 更新证书并重启 Nginx

### 浏览器显示不安全
- 如果使用自签名证书，这是正常的
- 如果使用正式证书，检查证书链是否完整

## 📞 获取帮助

如有问题，请查看：
- Nginx 日志: `docker-compose logs nginx`
- Let's Encrypt 文档: https://letsencrypt.org/docs/
- Certbot 文档: https://certbot.eff.org/

---

**注意**: 
- 不要将私钥文件（.key）提交到 Git 仓库
- 定期检查证书有效期
- 生产环境必须使用正式 SSL 证书
