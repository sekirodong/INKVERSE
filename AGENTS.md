# 项目 Agent 规则：AstrBot（墨见浮生 / Astryx）

> 本文件基于 Personal Software Engineering Playbook 规范定制。项目级规则优先于全局规则；密钥与不可逆操作条款不可放宽。
> 规则来源：`docs/standards/rules.yaml`（30 条 Web 基线规则 + 本项目 AI/支付补充条款）。

## 1. 项目概览

- 目标：墨见浮生（Astryx）前后端分离 AI 心理/玄学内容与社区平台（含塔罗、八字、九数、灵迹、MBTI、桃花谭匹配、灵魂报告、墨币与支付、RBAC 管理后台）。
- 技术栈：
  - 后端：Python 3.10+ / Flask 3.1 / SQLAlchemy 2 / Alembic / Redis / Celery / pytest / ruff
  - 前端：Vue 3.4 / TypeScript 5.3 / Vite 5 / Pinia / Element Plus / Tailwind CSS 3 / Vitest
- 运行方式：
  - 后端开发：`cd AstrBot && python run.py`
  - 前端桌面开发：`cd AstrBotUI/vue-app && npm run dev`
  - 前端移动开发：`cd AstrBotUI/vue-app && npm run dev:mobile`
- 测试与类型检查命令：
  - 后端测试：`cd AstrBot && pytest -q`
  - 前端测试：`cd AstrBotUI/vue-app && npx vitest run`
  - 前端类型检查与构建：`cd AstrBotUI/vue-app && npm run build:check`
- 门禁命令：`python automation/gate.py --all`

## 2. 架构与目录

```
AstrBot/                     # Flask 后端（API + RBAC Admin + Alembic）
  app/
    config.py                # 环境配置（生产强制 SECRET_KEY）
    models/                  # SQLAlchemy ORM 模型
    routes/                  # REST API 路由层
    services/                # 业务逻辑与 AI 双脑服务
    repositories/            # 数据访问层
    utils/                   # 鉴权装饰器、响应封装、AI 重试与代理
    admin/                   # 独立 RBAC 管理后台模块
  migrations/                # Alembic 数据库迁移
  tests/                     # 后端单元/集成/属性测试
AstrBotUI/
  vue-app/                   # 生产前端（桌面端 + 移动端双入口）
    src/
      views/                 # 业务页面
      components/            # 公共与业务组件
      admin/                 # 管理后台前端
      services/              # API 与 AI 客户端服务
      stores/                # Pinia 状态管理
deploy/                      # 部署配置与 Nginx 模板（不含大体积镜像包）
docs/                        # 项目报告与工程规范（docs/standards/）
scripts/                     # 运维与 RBAC 迁移脚本
automation/                  # Playbook 自动化门禁脚本
artifacts/                   # 门禁、评审、审批审计产物
```

约束：
- 依赖方向：`routes -> services -> repositories -> models`；禁止在路由层直接拼接 SQL 或堆积复杂业务逻辑。
- 前后端边界：前端禁止包含任何服务端密钥或私密第三方 API Key；所有权限校验必须在后端可信层强制执行。

## 3. 安全要求（项目特定）

- 认证方式：普通用户采用邮箱 + 密码（bcrypt）+ `HttpOnly`/`Secure`/`SameSite` 会话 Cookie；管理后台采用 JWT（Access 15m / Refresh 7d）+ Redis 黑名单。
- 授权模型：服务端通过 `@require_auth` 与 RBAC 权限装饰器校验功能级与数据级归属。
- 密钥来源：仅从环境变量 / `.env` 读取；仓库只允许提交 `.env.example` / `.env.template`。
- 数据库：SQLAlchemy ORM 参数化查询；禁止字符串拼接 SQL。
- 第三方与 AI API：DeepSeek / 虎皮椒支付等外部调用必须走 HTTPS + 证书校验 + 有界超时/重试；支付回调必须严格验签与幂等校验；用户输入与外部内容一律视为不可信数据（防 Prompt 注入）。
- 日志：不得记录密码、完整令牌、密钥、Cookie 或用户明文 PII（邮箱/手机号等）。

## 4. 高风险路径（修改前必须方案 + 人工批准）

- `AstrBot/app/routes/auth.py`
- `AstrBot/app/routes/payment.py`
- `AstrBot/app/routes/ink_coin.py`
- `AstrBot/app/services/auth_service.py`
- `AstrBot/app/admin/**`
- `AstrBot/app/config.py`
- `AstrBot/migrations/**`
- `docker-compose*.yml`, `**/Dockerfile`, `.github/workflows/**`

高风险操作包括：认证/授权逻辑、密钥与配置、数据库迁移、数据删除、支付与墨币账务、生产部署。

## 5. 工作流

1. 方案：高风险变更先写 `plan.md`（目标、非目标、验收、风险、文件、回滚）。
2. 批准：高风险变更需要 `artifacts/approval.json`。
3. 实现：小步提交，附前后端对应测试。
4. 验证：`python automation/gate.py --all` 与前端 `build:check` / `vitest` 必须通过。
5. 审查：独立 Reviewer 生成 `artifacts/review.json`；作者不得自审。
6. 验收：人确认后合并。

## 6. 修改边界

- 只改与任务相关的文件；不重构无关代码；不随意升级依赖。
- 不修改 `automation/`、`.githooks/`、`.github/workflows/` 来绕过门禁。
- 不提交 `.env`、私钥/证书、数据库文件、构建产物与临时调试脚本。
- 不执行 `git push --force`、不改写历史，除非人工批准。

## 7. 技能

工程技能位于 `.dsh/skills/`（镜像 `.agents/skills/`），UI 优化技能位于 `.agents/skills/`：
- 工程类：`feature-planning`, `architecture-review`, `secure-coding`, `code-review`, `security-audit`, `testing`, `release-check`, `incident-response`
- UI/设计类：`21st-ui-explore`, `21st-ui-review`, `21st-ui-build`, `ui-ux-pro-max`, `frontend-design`, `design-system`, `ui-styling`

## 8. 完成定义（DoD）

- [ ] 验收标准逐条满足
- [ ] 门禁通过，产物在 `artifacts/`
- [ ] 独立审查通过，`reviewer != author`
- [ ] 高风险变更有人工批准
- [ ] 交付说明包含验证命令、结果与遗留风险
