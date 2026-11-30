# 墨见浮生管理后台后端

管理后台后端是 Flask 应用的一部分，位于 `AstrBot/app/admin/`。应用工厂 `app/__init__.py` 会注册这些蓝图，接口前缀为 `/api/admin`。

## 技术栈

- Flask 3.x
- Flask-JWT-Extended
- bcrypt
- SQLAlchemy / Flask-SQLAlchemy
- Flask-Migrate / Alembic
- Redis
- pytest / hypothesis

## 模块结构

```text
app/admin/
├── __init__.py                  # admin 蓝图和 route 蓝图导出
├── models/
│   ├── admin_user.py
│   ├── role.py
│   ├── permission.py
│   ├── dictionary.py
│   └── audit_log.py
├── routes/
│   ├── auth.py
│   ├── users.py
│   ├── roles.py
│   ├── permissions.py
│   ├── dictionary.py
│   ├── audit.py
│   ├── divination.py
│   ├── matching.py
│   └── announcement.py
├── services/
│   ├── admin_auth_service.py
│   ├── rbac_service.py
│   ├── audit_service.py
│   ├── dictionary_service.py
│   ├── divination_admin_service.py
│   └── matching_admin_service.py
└── utils/
    ├── jwt_utils.py
    ├── decorators.py
    ├── response.py
    └── error_handlers.py
```

## 主要能力

- 管理员登录、刷新、登出和当前用户查询。
- 用户管理、角色管理、权限管理和 RBAC 权限校验。
- 字典管理和审计日志查询。
- MBTI、塔罗、八字、占卜订单等内容管理。
- 匹配资料审核和匹配配置管理。
- 系统公告管理。

## 环境变量

管理后台使用后端统一配置，关键变量包括：

```env
DATABASE_URL=sqlite:///instance/data.db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=<strong-secret-key>
JWT_SECRET_KEY=<strong-jwt-secret>
JWT_ACCESS_TOKEN_EXPIRES=900
JWT_REFRESH_TOKEN_EXPIRES=604800
```

完整变量见 `../../docs/ENVIRONMENT_VARIABLES.md`。

## 启动

管理后台不单独启动，随 Flask 应用启动：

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

管理后台前端位于 `AstrBotUI/vue-app/src/admin/`，开发地址：

```text
http://localhost:5173/admin/login
```

## 测试

```bash
cd AstrBot
python -m pytest tests/admin
```

## 相关文档

- `API_DOCUMENTATION.md`：管理后台 API。
- `DEPLOYMENT.md`：部署说明。
- `../../docs/ENVIRONMENT_VARIABLES.md`：环境变量。