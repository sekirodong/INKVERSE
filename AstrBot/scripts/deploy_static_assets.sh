#!/bin/bash

# Static Assets Deployment Script
# 静态资源部署脚本
#
# 用途：部署前端静态资源（图片、数据文件等）
# 使用方法：./scripts/deploy_static_assets.sh [target_dir]

set -e

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

# 获取目标目录
TARGET_DIR=${1:-"../AstrBotUI/public"}
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

log_info "Deploying static assets to: $TARGET_DIR"

# 创建目标目录结构
mkdir -p "$TARGET_DIR/images/mascot"
mkdir -p "$TARGET_DIR/images/mbti"
mkdir -p "$TARGET_DIR/data"

# 1. 部署虚拟形象图片
log_info "Step 1: Deploying mascot images..."

SOURCE_MASCOT="../../new2/images"
if [ -d "$SOURCE_MASCOT" ]; then
    cp -r "$SOURCE_MASCOT"/* "$TARGET_DIR/images/mascot/"
    log_info "Mascot images deployed"
else
    log_warn "Mascot source directory not found: $SOURCE_MASCOT"
fi

# 2. 部署MBTI性格类型图片
log_info "Step 2: Deploying MBTI personality images..."

SOURCE_MBTI="../../new-MBTI"
if [ -d "$SOURCE_MBTI" ]; then
    # 复制16种性格类型图片
    for type in INTJ INTP ENTJ ENTP INFJ INFP ENFJ ENFP ISTJ ISFJ ESTJ ESFJ ISTP ISFP ESTP ESFP; do
        if [ -f "$SOURCE_MBTI/${type}-removebg-preview.png" ]; then
            cp "$SOURCE_MBTI/${type}-removebg-preview.png" "$TARGET_DIR/images/mbti/${type}.png"
        fi
    done
    log_info "MBTI images deployed"
else
    log_warn "MBTI source directory not found: $SOURCE_MBTI"
fi

# 3. 部署MBTI题目数据
log_info "Step 3: Deploying MBTI questions data..."

SOURCE_MBTI_JSON="../../new-MBTI/MBTI.json"
if [ -f "$SOURCE_MBTI_JSON" ]; then
    cp "$SOURCE_MBTI_JSON" "$TARGET_DIR/data/mbti-questions.json"
    log_info "MBTI questions data deployed"
else
    log_warn "MBTI questions file not found: $SOURCE_MBTI_JSON"
fi

# 4. 优化图片（如果安装了ImageMagick）
if command -v convert &> /dev/null; then
    log_info "Step 4: Optimizing images..."
    
    # 优化mascot图片
    for img in "$TARGET_DIR/images/mascot"/*.{png,jpg,jpeg} 2>/dev/null; do
        if [ -f "$img" ]; then
            convert "$img" -quality 85 -strip "$img"
        fi
    done
    
    # 优化MBTI图片
    for img in "$TARGET_DIR/images/mbti"/*.png 2>/dev/null; do
        if [ -f "$img" ]; then
            convert "$img" -quality 85 -strip "$img"
        fi
    done
    
    log_info "Image optimization completed"
else
    log_warn "ImageMagick not found, skipping image optimization"
fi

# 5. 生成资源清单
log_info "Step 5: Generating asset manifest..."

cat > "$TARGET_DIR/asset-manifest.json" << EOF
{
  "version": "1.0.0",
  "generated_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "assets": {
    "mascot": {
      "path": "/images/mascot",
      "files": $(ls "$TARGET_DIR/images/mascot" 2>/dev/null | jq -R -s -c 'split("\n")[:-1]' || echo '[]')
    },
    "mbti": {
      "path": "/images/mbti",
      "files": $(ls "$TARGET_DIR/images/mbti" 2>/dev/null | jq -R -s -c 'split("\n")[:-1]' || echo '[]')
    },
    "data": {
      "path": "/data",
      "files": $(ls "$TARGET_DIR/data" 2>/dev/null | jq -R -s -c 'split("\n")[:-1]' || echo '[]')
    }
  }
}
EOF

log_info "Asset manifest generated"

# 6. 验证部署
log_info "Step 6: Verifying deployment..."

ERRORS=0

# 检查关键文件
if [ ! -f "$TARGET_DIR/data/mbti-questions.json" ]; then
    log_warn "MBTI questions file not found"
    ERRORS=$((ERRORS + 1))
fi

# 检查MBTI图片（至少应该有16张）
MBTI_COUNT=$(ls "$TARGET_DIR/images/mbti"/*.png 2>/dev/null | wc -l)
if [ "$MBTI_COUNT" -lt 16 ]; then
    log_warn "Expected 16 MBTI images, found $MBTI_COUNT"
    ERRORS=$((ERRORS + 1))
fi

if [ $ERRORS -eq 0 ]; then
    log_info "Verification passed"
else
    log_warn "Verification completed with $ERRORS warnings"
fi

# 7. 部署总结
log_info "========================================="
log_info "Static assets deployment completed!"
log_info "========================================="
log_info "Target directory: $TARGET_DIR"
log_info "Mascot images: $(ls "$TARGET_DIR/images/mascot" 2>/dev/null | wc -l) files"
log_info "MBTI images: $MBTI_COUNT files"
log_info "Data files: $(ls "$TARGET_DIR/data" 2>/dev/null | wc -l) files"
log_info "========================================="

exit 0
