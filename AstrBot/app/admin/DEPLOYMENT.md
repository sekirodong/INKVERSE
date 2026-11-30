# 管理后台后端部署说明

管理后台后端是 Flask 应用的一部分，不单独启动。应用工厂 `app/__init__.py` 会注册 `app/admin/` 下的管理后台蓝图，接口前缀为 `/api/admin`。

## 相关代码

- `app/admin/__init__.py`：管理后台蓝图导出。
- `app/admin/routes/`：认证、用户、角色、权限、字典、审计、占卜、匹配和公告路由。
- `app/admin/services/`：认证、RBAC、审计、字典、占卜和匹配服务。
- `app/admin/models/`：管理员、角色、权限、字典和审计日志模型。
- `app/admin/utils/`：JWT、响应、错误处理和权限装饰器。

## 启动方式

本地：

```bash
cd AstrBot
python run.py
```

Docker：

```bash
cd AstrBot
docker-compose up -d
docker-compose exec web flask db upgrade
```

## 前端入口

管理后台前端位于 `AstrBotUI/vue-app/src/admin/`，开发地址为：

```text
http://localhost:5173/admin/login
```

## 必要配置

- `SECRET_KEY`
- `JWT_SECRET_KEY`
- `JWT_ACCESS_TOKEN_EXPIRES`
- `JWT_REFRESH_TOKEN_EXPIRES`
- `DATABASE_URL`
- `REDIS_URL`
- `CORS_ORIGINS`

更多变量见 `../../docs/ENVIRONMENT_VARIABLES.md`。