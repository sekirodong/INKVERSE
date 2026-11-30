# AstrBot 后端文档索引

本目录只保留后端长期维护文档。当前事实以 `app/__init__.py`、`app/config.py`、`app/routes/`、`app/admin/`、`migrations/versions/` 和 `tests/` 为准。

## 快速入口

- [Quick Start](./QUICK_START.md)：后端本地和 Docker 启动流程。
- [Configuration](./CONFIGURATION.md)：运行配置、服务依赖、部署注意事项。
- [Environment Variables](./ENVIRONMENT_VARIABLES.md)：`app/config.py` 当前读取的环境变量。
- [WeCom Deployment Guide](./WECOM_DEPLOYMENT_GUIDE.md)：企业微信相关配置参考。
- [API](./API.md)：用户端基础 API 说明。
- [Frontend Integration API](./API_DOCUMENTATION.md)：前端集成接口说明。
- [User Guide](./USER_GUIDE.md)：用户功能说明。
- [Monitoring Guide](./MONITORING_GUIDE.md)：日志与监控说明。

## 当前后端结构

```text
AstrBot/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── routes/
│   ├── services/
│   ├── repositories/
│   ├── models/
│   ├── utils/
│   └── admin/
├── migrations/versions/
├── tests/
├── docs/
├── run.py
├── celery_worker.py
└── docker-compose.yml
```

## 文档维护规则

- 新增配置时，同时更新 `CONFIGURATION.md` 和 `ENVIRONMENT_VARIABLES.md`。
- 新增或调整路由时，同步更新相关 API 文档。
- 不再新增“最终报告”“完成报告”“阶段总结”作为长期文档；这些信息应合并到 README 或对应指南。