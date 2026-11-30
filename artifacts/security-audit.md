# AstrBot（墨见浮生）安全审计报告

> 审计依据：`docs/standards/rules.yaml`（`SEC-001`..`SEC-015`, `DEP-001`, `DEP-002`）与 `AGENTS.md`  
> 审计日期：2026-11-30  
> 审计范围：`AstrBot/app/**`、`AstrBotUI/vue-app/src/**`、`docker-compose*.yml`、依赖清单与密钥配置

---

## 一、资产与信任边界清单
- **认证入口**：普通用户会话 Cookie（`AstrBot/app/routes/auth.py` + `bcrypt`）；RBAC 管理后台 JWT Access/Refresh + Redis 黑名单（`AstrBot/app/admin/`）。
- **数据存储**：SQLAlchemy 2 ORM（SQLite / PostgreSQL），可选 Redis 缓存与黑名单。
- **外部集成与支付**：DeepSeek / GLM-4 AI 接口（HTTPS 代理），虎皮椒支付网关与回调（`AstrBot/app/routes/payment.py`），QQ/SMTP 邮件发送。
- **前端边界**：`AstrBotUI/vue-app/`（Vue 3 SPA，通过相对路径 `/api/...` 访问后端，不含服务端密钥）。

---

## 二、Playbook 安全检查清单（11 项）

| 检查项 | 对应规则 | 状态 | 证据说明 |
| :--- | :--- | :--- | :--- |
| 无硬编码密钥；`.env` 未被跟踪 | `SEC-001`, `SEC-002` | **PASS** | `gitleaks` 全仓扫描 9.27 MB 返回 **0 leaks**；`git status` 仅见 `.env*.example`/`.template`，无真实 `.env`/`.key`/`.pem`。 |
| 前端产物不含服务端密钥 | `SEC-003` | **PASS** | `automation/policy.py` 扫描 `AstrBotUI/vue-app/src` 返回 **0 findings**；AI 调用已收敛至后端代理。 |
| 密码使用批准 KDF | `SEC-005` | **PASS** | 用户与管理员密码均使用 `bcrypt` 哈希存储；`policy.py` 0 处弱哈希命中。 |
| 登录有限速 / 反自动化 | `SEC-006` | **WARN（中）** | 注册含图形/邮箱验证码、管理后台含账号锁定，但普通用户 `/api/auth/login` 与 `/api/auth/reset-password` 缺少显式 IP/账号限速。 |
| 授权在服务端强制执行 | `SEC-007` | **PASS（需补测试）** | 业务路由普遍挂接 `@require_auth`，管理后台使用 RBAC 权限装饰器；建议补充自动化越权（IDOR）负向用例。 |
| 查询参数化，无命令注入 | `SEC-010`, `SEC-012` | **PASS** | 全仓无字符串拼接 SQL（仅 `status.py:49` 健康检查 `text("SELECT 1")`）；无 `eval()`、`exec()`、`shell=True`。 |
| 输出编码，无直接 XSS 拼接 | `SEC-011` | **PASS** | 前端仅 2 处 `v-html`（`InquiryView.vue:150`、`PeachBlossomView.vue:98`），均已先经 `escapeHtml()` 转义。 |
| Cookie 安全属性正确 | `SEC-008` | **PASS（生产需校验）** | `auth.py:17,241` 登录与登出均已设置 `httponly=True`、`secure=SESSION_COOKIE_SECURE`、`samesite`（`policy.py` 2 处为跨行正则误报）。 |
| 外部通信 TLS + 证书校验 | `SEC-009` | **PASS** | 后端全仓未发现 `verify=False`、`CERT_NONE` 或明文外部 `http://` 调用。 |
| 日志无敏感信息；错误不泄露堆栈 | `SEC-013`, `SEC-014` | **FAIL（高）** | **发现 1 处高危日志泄露密钥**：`AstrBot/app/routes/payment.py:157` 在 `DEBUG` 日志中直接输出含支付 `api_key` 的签名原文。 |
| 依赖无未处置 HIGH/CRITICAL | `DEP-001` | **FAIL（高）** | `AstrBot/requirements-base.txt` 检出 **8 条 OSV 漏洞通告**（`Flask==3.1.2` ×2、`Flask-CORS==5.0.0` ×6），且 `requirements.txt` 未全量 `==` 锁版。 |

---

## 三、按严重度排序的发现详情

### [高] FIND-001：支付签名调试日志泄露支付网关密钥（`SEC-013`）
- **位置**：`AstrBot/app/routes/payment.py:156-157`
- **证据**：
  ```python
  sign_str += api_key  # ← 直接拼接，不加 &key=
  logger.debug(f"虎皮椒签名字符串: {sign_str}")
  ```
- **风险**：若任意环境开启 `DEBUG` 日志，虎皮椒支付网关的 `api_key`（AppSecret）将被明文写入日志文件，导致攻击者可伪造支付成功回调。
- **修复建议**：删除该行日志，或仅记录参数键名列表（严禁输出 `api_key` 或完整 `sign_str`）。*（因 `payment.py` 属高风险路径，待人工批准后修改）*

### [高] FIND-002：Python 依赖存在已知 OSV 漏洞且未全量锁版（`DEP-001`）
- **位置**：`AstrBot/requirements.txt`、`AstrBot/requirements-base.txt`（扫描原始产物：`artifacts/deps-osv.json`）
- **证据**：`automation/dep_scan.py` 对 `requirements.txt` 识别到 0 个 `==` 锁定包；对 `requirements-base.txt` 检出 8 条通告：
  - `Flask==3.1.2`：`GHSA-68rp-wp8r-4726`、`PYSEC-2026-2151`
  - `Flask-CORS==5.0.0`：`GHSA-43qf-4rqw-9q2g`、`GHSA-7rxf-gvfg-47g4`、`GHSA-8vgw-p6qm-5gr7`、`PYSEC-2026-1383`、`PYSEC-2026-1384`、`PYSEC-2026-1385`
- **修复建议**：升级 `Flask` 与 `Flask-CORS` 至已修复版本，并生成全量 `==` 锁定的依赖清单后重跑 `dep_scan.py`。

### [中] FIND-003：支付回调验签未使用常量时间比较（`SEC-007` / 加密纵深）
- **位置**：`AstrBot/app/routes/payment.py:358`
- **证据**：`verified = any(callback_hash == xunhu_sign(params, k) for k in candidate_keys)`
- **修复建议**：改用 `hmac.compare_digest(callback_hash, xunhu_sign(params, k))` 防时序侧信道攻击。

### [中] FIND-004：普通用户登录与密码重置缺少显式速率限制（`SEC-006`）
- **位置**：`AstrBot/app/routes/auth.py`（`/api/auth/login`、`/api/auth/reset-password`）
- **风险**：面对暴力破解或撞库自动化请求缺少 IP / 账号级限速防线。
- **修复建议**：引入 `Flask-Limiter` 或基于 Redis/内存的滑动窗口限速器（如每分钟 ≤ 10 次）。

### [低] FIND-005：管理后台 JWT 日志误报与脱敏规范（`SEC-013`）
- **位置**：`AstrBot/app/admin/services/admin_auth_service.py`、`AstrBot/app/admin/utils/jwt_utils.py`
- **说明**：`policy.py` 命中的 22 处 `SEC-013` 均为记录 `Token JTI` 或异常文案的启发式误报，未输出完整 JWT；但建议统一改为仅记录 `jti[:8]`，降低日志敏感度。

---

## 四、未验证 / 降级项（透明披露）
1. **前端 npm 依赖漏洞扫描（`npm audit`）**：本次未联网执行 `npm audit`，上线前建议在 `AstrBotUI/vue-app` 执行一次。
2. **后端自动化安全回归测试（`pytest`）**：本地 `.venv` 尚未安装 `pytest`，需安装后运行 `AstrBot/tests/` 全量测试（含越权与认证负向用例）。
3. **生产 HTTPS 与 Cookie 实测**：`SESSION_COOKIE_SECURE` 需在生产 `.env` 中显式配置为 `true` 并通过 HTTPS 响应头实测验证。


---

## 五、已批准修复与复测记录（2026-11-30）
依据人工批准记录 `artifacts/approval.json`，已完成以下高/中危项修复并复测通过：
- **FIND-001（已修复）**：移除 `AstrBot/app/routes/payment.py` 中输出含 `api_key` 的 `sign_str` 调试日志。
- **FIND-002（已修复）**：升级 `AstrBot/requirements-base.txt` 中 `Flask==3.1.3` 与 `Flask-CORS==6.0.0`，重跑 `automation/dep_scan.py` 结果为 **`no known vulnerabilities in 4 pinned packages`**（退出码 `0`）。
- **FIND-003（已修复）**：`AstrBot/app/routes/payment.py:358` 回调验签改为常量时间比较 `hmac.compare_digest`。
- **密钥复测**：`gitleaks` 全仓扫描 9.27 MB 返回 **0 leaks**。
