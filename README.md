# 墨见浮生 · Astryx (AstrBot)

前后端分离的 AI 东方玄学与心理探索平台，融合「宋韵宣纸 · 留白画卷」设计语言与全栈 RBAC 工程架构。

## 核心功能
- **每日一签（Omikuji）**：宋韵青竹签筒仪式动画、每日运势简笺与墨币签到。
- **AI 塔罗灵视（Aetheria）**：每日指引、专项问答、凯尔特十字牌阵与占卜历史归档。
- **八字排盘与灵宫九数**：四柱干支排盘、五行流年分析、生命灵数图谱与 AI 深度解读。
- **灵魂 MBTI 与藏经阁**：MBTI 人格测试、个人灵魂卷轴归档、墨币资产与交易记录。
- **桃花谭（灵魂匹配与私语）**：四卷问心问卷、AI 灵魂画像、每周同频缘分匹配与双向私语聊天。
- **RBAC 管理后台**：独立的管理员认证（JWT + Redis 黑名单）、角色权限、数据字典与审计日志。

## 技术栈
- **后端（`AstrBot/`）**：Python 3.10+ / Flask 3.1 / SQLAlchemy 2 / Alembic / Redis / Celery / pytest / ruff
- **前端（`AstrBotUI/vue-app/`）**：Vue 3.4 / TypeScript 5.3 / Vite 5 / Pinia / Element Plus / Tailwind CSS 3 / Vitest
- **工程治理**：内置 Personal Software Engineering Playbook 质量门禁（`automation/gate.py`、`gitleaks`、`policy.py`、GitHub Actions CI）

## 快速启动

### 1. 配置环境变量
```bash
cp AstrBot/.env.example AstrBot/.env
# 按需填入 SECRET_KEY、DEEPSEEK_API_KEY 等配置（严禁提交真实 .env）
```

### 2. 启动后端（端口 8000）
```bash
cd AstrBot
pip install -r requirements.txt
python run.py
```

### 3. 启动前端（桌面端 5173 / 移动端 5174）
```bash
cd AstrBotUI/vue-app
npm install
npm run dev          # 桌面端与自适应入口
npm run dev:mobile   # 移动端专用入口
```

### 4. Docker Compose 部署
```bash
docker compose -f docker-compose.deploy.yml up -d --build
```

## 质量检查与构建
```bash
# 前端生产构建
cd AstrBotUI/vue-app && npm run build

# 前端单元测试
cd AstrBotUI/vue-app && npx vitest run

# 后端代码检查与测试
ruff check AstrBot/app
cd AstrBot && pytest -q
```

## 开源协议
本项目采用 [MIT License](./LICENSE) 开源。
