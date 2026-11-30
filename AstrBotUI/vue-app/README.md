# AstrBotUI Vue 前端

这是墨见浮生项目的 Vue 3 前端应用，包含桌面端、移动端入口和管理后台。

## 技术栈

- Vue 3.4
- TypeScript 5.3
- Vite 5
- Vue Router 4.6
- Pinia 3.0
- Element Plus 2.13
- Axios 1.13
- Chart.js / vue-chartjs
- lunar-javascript
- lucide-vue-next
- Tailwind CSS
- Vitest / @vue/test-utils / happy-dom

## 目录结构

```text
vue-app/
├── package.json
├── vite.config.ts               # 桌面端配置，dev 5173，preview 4173，dist/
├── vite.config.mobile.ts        # 移动端配置，dev 5174，preview 4174，dist-mobile/
├── public/
└── src/
    ├── main.ts                  # 桌面端入口
    ├── main.mobile.ts           # 移动端入口
    ├── App.vue                  # 根组件
    ├── router/
    │   ├── index.ts             # 桌面端路由
    │   └── mobile.ts            # 移动端路由
    ├── views/                   # 用户端页面
    ├── components/              # 通用与功能组件
    ├── services/                # API、AI、业务服务封装
    ├── composables/             # 组合式逻辑
    ├── stores/                  # 用户端 Pinia store
    ├── admin/                   # 管理后台前端
    ├── data/                    # 题库和静态数据
    └── tests/                   # 测试设置
```

## 当前 npm scripts

```bash
npm run dev             # 桌面端开发服务，端口 5173
npm run dev:mobile      # 移动端开发服务，端口 5174
npm run build           # 桌面端构建到 dist/
npm run build:mobile    # 移动端构建到 dist-mobile/
npm run build:check     # vue-tsc + vite build
npm run build:verify    # build + verify-build.js
npm run build:all       # 桌面端 + 移动端构建
npm run preview         # 桌面端预览，端口 4173
npm run preview:mobile  # 移动端预览，端口 4174
npm run test            # Vitest run
npm run test:watch      # Vitest watch
npm run test:ui         # Vitest UI
```

当前只保留上表列出的测试脚本。

## 快速开始

```bash
cd AstrBotUI/vue-app
npm install
npm run dev
```

移动端开发：

```bash
npm run dev:mobile
```

后端默认由 Vite 代理访问：

- `/api` -> `http://localhost:5000`
- `/auth` -> `http://localhost:5000`
- 桌面端还代理 `/cards` -> `http://localhost:5000`

## 用户端路由

桌面端路由由 `src/router/index.ts` 定义：

| Path | View |
|---|---|
| `/login` | `LoginView.vue` |
| `/register` | `RegisterView.vue` |
| `/dashboard` | `DashboardView.vue` |
| `/profile` | `ProfileView.vue` |
| `/soul-colorist` | `SoulColoristView.vue` |
| `/mbti` | `MBTIView.vue` |
| `/tarot` | `AetheriaView.vue` |
| `/lingji` | `LingjiView.vue` |
| `/nine-numbers` | `NineNumbersView.vue` |
| `/bazi` | `BaziView.vue` |
| `/peachblossom` | `PeachBlossomView.vue` |
| `/inquiry` | `InquiryView.vue` |
| `/notifications` | `NotificationCenterView.vue` |
| `/recharge` | `RechargeView.vue` |

移动端路由由 `src/router/mobile.ts` 定义：

| Path | View |
|---|---|
| `/login` | `LoginView.vue` |
| `/register` | `RegisterView.vue` |
| `/` | `AppMobile.vue` |
| `/profile` | `ProfileView.vue` |
| `/soul-colorist` | `SoulColoristView.vue` |
| `/mbti` | `MBTIView.vue` |

## 管理后台

管理后台代码位于 `src/admin/`，路由合并到桌面端 router 中，详见 `src/admin/README.md`。

主要入口：

- `/admin/login`
- `/admin/dashboard`
- `/admin/users`
- `/admin/roles`
- `/admin/permissions`
- `/admin/dictionary`
- `/admin/audit`
- `/admin/announcements`
- `/admin/divination/*`
- `/admin/matching/*`

## API 服务

用户端 API 封装位于 `src/services/api.ts`：

- `metaphysics`：墨币、抽签、MBTI、八字、塔罗、生命灵数、桃花、灵魂报告、AI 代理。
- `conversation`：创建会话、保存消息、获取会话列表和消息。
- `auth`：登录、注册、登出、当前用户、邮箱验证。
- `notification`：通知状态和通知列表。

管理后台 API 封装位于 `src/admin/api/admin.ts`，基于 Axios，base URL 为 `/api/admin`。

## 构建与验证

```bash
npm run build:check
npm run test
npm run build:all
```

构建产物：

- 桌面端：`dist/`
- 移动端：`dist-mobile/`

## 与后端联调

1. 启动后端：`cd AstrBot && python run.py`
2. 启动前端：`cd AstrBotUI/vue-app && npm run dev`
3. 浏览器访问 `http://localhost:5173`

如果移动端端口 `5174` 需要跨域访问后端，请在后端 `CORS_ORIGINS` 加入 `http://localhost:5174`。