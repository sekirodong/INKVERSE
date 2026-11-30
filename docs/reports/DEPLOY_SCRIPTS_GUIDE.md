# AstrBot 部署脚本使用指南

## 概述

本项目提供了四个部署脚本，用于不同的部署场景。所有脚本都使用统一的配置文件 `deploy_config.py` 来管理部署参数。

## 脚本说明

### 1. [fast_deploy.py](file:///d:/AI/AI/AstrBot/fast_deploy.py) (推荐)
**特点**: 速度最快，通过压缩包传输效率高

**功能**:
- 将项目打包成 `AstrBot_deploy.zip`（排除 `node_modules`、`.git` 等无关目录）
- 通过 SFTP 将压缩包一次性上传到服务器
- 自动解压、同步文件到 `backend` 和 `frontend-dist` 目录
- 执行 `docker compose build/up`

**使用方式**:
```bash
# 完整部署（创建压缩包并部署）
python fast_deploy.py

# 仅创建压缩包
python fast_deploy.py --skip-deploy

# 仅部署（假设压缩包已存在）
python fast_deploy.py --skip-zip

# 使用开发环境配置
python fast_deploy.py --env development
```

### 2. [deploy_script.py](file:///d:/AI/AI/AstrBot/deploy_script.py)
**特点**: 逐个文件检查大小并上传，适合小规模更新

**功能**:
- 逐个文件检查大小并上传
- 同步文件后运行 Docker 部署命令
- 智能跳过未更改的文件

**使用方式**:
```bash
# 完整同步部署
python deploy_script.py

# 模拟运行（不实际执行）
python deploy_script.py --dry-run

# 仅同步文件，不部署
python deploy_script.py --skip-deploy
```

### 3. [run_remote.py](file:///d:/AI/AI/AstrBot/run_remote.py)
**特点**: 简化版远程执行脚本

**功能**:
- 模式1: 仅远程部署（假设服务器上已有压缩包）
- 模式2: 上传压缩包并部署
- 执行解压和 Docker 重建命令

**使用方式**:
```bash
# 仅远程部署（假设压缩包已存在）
python run_remote.py

# 上传压缩包并部署
python run_remote.py --upload-zip

# 仅检查服务器状态
python run_remote.py --check-only
```

### 4. [quick_fix.sh](file:///d:/AI/AI/AstrBot/quick_fix.sh)
**特点**: 服务器端快速修复脚本

**功能**:
- 在服务器本地运行（`/opt/astryx` 目录下）
- 快速修复配置问题（如超时设置、缺失文件等）
- 检查并重启容器

**使用方式**:
```bash
# 在服务器上执行
cd /opt/astryx
bash quick_fix.sh
```

## 配置文件

### [deploy_config.py](file:///d:/AI/AI/AstrBot/deploy_config.py)
所有部署参数都集中在这个配置文件中。

**主要配置项**:
```python
# 服务器配置
SERVER_HOST = "<server-ip>"
SERVER_PORT = 22
SERVER_USERNAME = "root"
SERVER_PASSWORD = "<server-password>"
REMOTE_DIR = "/opt/astryx"

# 本地路径配置
PROJECT_ROOT = Path(r"d:\AI\AI\AstrBot")
ZIP_OUTPUT_DIR = Path(r"d:\AI\AI")
ZIP_NAME = "AstrBot_deploy.zip"

# 排除目录和文件
EXCLUDE_DIRS = {'node_modules', '.git', '__pycache__', ...}
EXCLUDE_EXTS = {'.pyc', '.zip', '.ctl', ...}
EXCLUDE_FILES = {'AstrBot_deploy.zip', '.env', ...}

# Docker配置
DOCKER_COMPOSE_FILE = "docker-compose.deploy.yml"
DOCKER_SERVICES = ["web", "nginx"]
```

**环境配置**:
- `ProductionConfig`: 生产环境配置（默认）
- `DevelopmentConfig`: 开发环境配置

## 部署流程

### 推荐部署流程（使用 fast_deploy.py）

1. **准备阶段**
   ```bash
   # 检查配置
   python deploy_config.py
   
   # 测试脚本
   python test_deploy_scripts.py
   ```

2. **完整部署**
   ```bash
   # 执行完整部署（创建压缩包 + 上传 + 部署）
   python fast_deploy.py
   ```

3. **关键步骤: 数据库迁移（如存在表确实、500错误时必须执行）**
   ```bash
   # 部署完成后登录到云服务器，并执行数据库同步迁移：
   docker exec astryx-backend flask db upgrade
   # 或者若名为web：docker-compose exec web flask db upgrade
   ```

4. **增量更新**
   ```bash
   # 如果只有代码更改，可以跳过创建压缩包
   python fast_deploy.py --skip-zip
   
   # 或者使用文件同步方式
   python deploy_script.py
   ```

### 故障排除流程

1. **服务器端问题**
   ```bash
   # 在服务器上执行快速修复
   cd /opt/astryx
   bash quick_fix.sh
   ```

2. **重新部署**
   ```bash
   # 使用远程部署（假设压缩包已存在）
   python run_remote.py
   
   # 或者重新上传并部署
   python run_remote.py --upload-zip
   ```

## 日志文件

每个脚本都会生成相应的日志文件：
- `deploy.log` - fast_deploy.py 的日志
- `deploy_sync.log` - deploy_script.py 的日志
- `remote_deploy.log` - run_remote.py 的日志

## 安全注意事项

1. **敏感信息**: 配置文件中包含服务器密码，请妥善保管
2. **备份**: 部署前建议备份重要数据
3. **测试**: 在生产环境部署前，先在测试环境验证
4. **监控**: 部署后检查服务状态和日志

## 常见问题

### Q1: 部署失败，提示认证错误
**A**: 检查 `deploy_config.py` 中的服务器凭据是否正确。

### Q2: 压缩包太大，上传慢
**A**: 确保 `EXCLUDE_DIRS` 包含了所有不必要的目录（如 `node_modules`, `venv` 等）。

### Q3: Docker 构建失败
**A**: 检查服务器上的 Docker 环境，确保有足够的磁盘空间和内存。

### Q4: 文件同步太慢
**A**: 对于大量小文件，建议使用 `fast_deploy.py` 而不是 `deploy_script.py`。

### Q5: 如何自定义排除规则
**A**: 修改 `deploy_config.py` 中的 `EXCLUDE_DIRS`, `EXCLUDE_EXTS`, `EXCLUDE_FILES`。

## 性能优化建议

1. **使用 fast_deploy.py**: 对于大型项目，压缩包传输比逐个文件传输快得多
2. **合理排除文件**: 确保排除所有不必要的文件和目录
3. **网络优化**: 确保本地到服务器的网络连接稳定
4. **服务器准备**: 部署前确保服务器有足够的资源（磁盘、内存）

## 扩展开发

### 添加新的部署脚本
1. 继承自配置类：`from deploy_config import get_config`
2. 实现部署逻辑
3. 添加命令行参数解析
4. 添加日志记录

### 修改配置
1. 直接编辑 `deploy_config.py`
2. 添加新的环境配置类
3. 更新排除规则

## 版本历史

### v2.0 (当前版本)
- 统一配置文件管理
- 添加详细的日志记录
- 改进错误处理
- 添加性能统计
- 支持多种部署模式

### v1.0 (原始版本)
- 基本的部署功能
- 硬编码配置
- 简单的错误处理

---

**注意**: 部署前请确保已阅读并理解所有配置项，特别是服务器凭据和排除规则。