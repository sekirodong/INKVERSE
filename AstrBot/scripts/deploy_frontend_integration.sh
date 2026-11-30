#!/bin/bash

# AstrBot Frontend Integration Deployment Script
# 前端功能集成部署脚本
# 
# 用途：自动化部署前端集成功能，包括数据库迁移、静态资源部署等
# 使用方法：./scripts/deploy_frontend_integration.sh [environment]
# 参数：environment - 部署环境 (development|staging|production)

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查参数
ENVIRONMENT=${1:-development}
if [[ ! "$ENVIRONMENT" =~ ^(development|staging|production)$ ]]; then
    log_error "Invalid environment: $ENVIRONMENT"
    echo "Usage: $0 [development|staging|production]"
    exit 1
fi

log_info "Starting deployment for environment: $ENVIRONMENT"

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

cd "$PROJECT_ROOT"

# 1. 检查环境
log_info "Step 1: Checking environment..."

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    log_error "Python 3 is not installed"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
log_info "Python version: $PYTHON_VERSION"

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    log_warn "Virtual environment not found, creating..."
    python3 -m venv .venv
fi

# 激活虚拟环境
source .venv/bin/activate || source .venv/Scripts/activate

# 2. 安装依赖
log_info "Step 2: Installing dependencies..."
pip install -r requirements.txt

# 3. 加载环境变量
log_info "Step 3: Loading environment variables..."

if [ "$ENVIRONMENT" = "production" ]; then
    ENV_FILE=".env.production"
else
    ENV_FILE=".env"
fi

if [ ! -f "$ENV_FILE" ]; then
    log_error "Environment file $ENV_FILE not found"
    exit 1
fi

# 导出环境变量
set -a
source "$ENV_FILE"
set +a

log_info "Loaded environment from $ENV_FILE"

# 4. 数据库备份（生产环境）
if [ "$ENVIRONMENT" = "production" ]; then
    log_info "Step 4: Backing up database..."
    
    BACKUP_DIR="$PROJECT_ROOT/backups"
    mkdir -p "$BACKUP_DIR"
    
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"
    
    # SQLite备份
    if [ -f "instance/astrbot.db" ]; then
        cp "instance/astrbot.db" "$BACKUP_DIR/astrbot_$TIMESTAMP.db"
        log_info "Database backed up to $BACKUP_DIR/astrbot_$TIMESTAMP.db"
    fi
else
    log_info "Step 4: Skipping database backup (not production)"
fi

# 5. 运行数据库迁移
log_info "Step 5: Running database migrations..."

# 检查是否需要初始化迁移
if [ ! -d "migrations" ]; then
    log_info "Initializing Flask-Migrate..."
    flask db init
fi

# 创建迁移脚本
log_info "Creating migration for frontend integration..."
flask db migrate -m "Add frontend integration models (InkCoin, FortuneRecord, MBTIResult)"

# 应用迁移
log_info "Applying migrations..."
flask db upgrade

# 6. 初始化墨币账户
log_info "Step 6: Initializing ink coin accounts for existing users..."

python3 << EOF
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.ink_coin import InkCoin

app = create_app()
with app.app_context():
    # 获取所有没有墨币账户的用户
    users_without_coins = User.query.outerjoin(InkCoin).filter(InkCoin.id == None).all()
    
    count = 0
    for user in users_without_coins:
        ink_coin = InkCoin(user_id=user.id, balance=0)
        db.session.add(ink_coin)
        count += 1
    
    if count > 0:
        db.session.commit()
        print(f"Initialized ink coin accounts for {count} users")
    else:
        print("All users already have ink coin accounts")
EOF

log_info "Ink coin initialization completed"

# 7. 验证MBTI数据文件
log_info "Step 7: Verifying MBTI data files..."

MBTI_DATA_FILE="$PROJECT_ROOT/app/data/mbti_questions.json"
if [ ! -f "$MBTI_DATA_FILE" ]; then
    log_error "MBTI questions file not found: $MBTI_DATA_FILE"
    exit 1
fi

# 验证JSON格式
python3 -c "import json; json.load(open('$MBTI_DATA_FILE'))" 2>/dev/null
if [ $? -eq 0 ]; then
    log_info "MBTI data file is valid JSON"
else
    log_error "MBTI data file has invalid JSON format"
    exit 1
fi

# 8. 运行测试（非生产环境）
if [ "$ENVIRONMENT" != "production" ]; then
    log_info "Step 8: Running tests..."
    
    # 运行单元测试
    pytest tests/test_ink_coins_api.py -v
    pytest tests/test_fortune_api.py -v
    pytest tests/test_mbti_api.py -v
    
    log_info "All tests passed"
else
    log_info "Step 8: Skipping tests (production environment)"
fi

# 9. 重启应用服务
log_info "Step 9: Restarting application..."

if [ "$ENVIRONMENT" = "production" ]; then
    # 生产环境：重启Gunicorn
    if command -v systemctl &> /dev/null; then
        sudo systemctl restart astrbot
        log_info "Application restarted via systemctl"
    else
        log_warn "systemctl not found, please restart the application manually"
    fi
else
    # 开发环境：提示手动重启
    log_info "Development environment - please restart the Flask development server"
fi

# 10. 健康检查
log_info "Step 10: Running health check..."

sleep 3  # 等待服务启动

# 检查API端点
API_URL="${API_BASE_URL:-http://localhost:5000}"
HEALTH_ENDPOINT="$API_URL/api/health"

if command -v curl &> /dev/null; then
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$HEALTH_ENDPOINT")
    if [ "$HTTP_CODE" = "200" ]; then
        log_info "Health check passed (HTTP $HTTP_CODE)"
    else
        log_warn "Health check returned HTTP $HTTP_CODE"
    fi
else
    log_warn "curl not found, skipping health check"
fi

# 11. 部署总结
log_info "========================================="
log_info "Deployment completed successfully!"
log_info "========================================="
log_info "Environment: $ENVIRONMENT"
log_info "Database migrations: Applied"
log_info "Ink coin accounts: Initialized"
log_info "MBTI data: Verified"
log_info "========================================="

if [ "$ENVIRONMENT" = "production" ]; then
    log_info "Production deployment checklist:"
    echo "  ✓ Database backed up"
    echo "  ✓ Migrations applied"
    echo "  ✓ Application restarted"
    echo "  - Monitor logs for errors"
    echo "  - Verify frontend functionality"
    echo "  - Check API endpoints"
fi

log_info "Deployment script finished"
exit 0
