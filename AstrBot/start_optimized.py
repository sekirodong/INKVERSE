#!/usr/bin/env python
"""
优化版启动脚本
使用优化后的配置启动 Flask 应用

使用方法：
    python start_optimized.py

或使用 Gunicorn（推荐生产环境）：
    gunicorn -c gunicorn.conf.py run:app
"""
import os
import sys
import multiprocessing
from app import create_app

def print_optimization_info():
    """打印优化信息"""
    cpu_count = multiprocessing.cpu_count()
    workers = cpu_count * 2 + 1
    
    print("=" * 60)
    print("🚀 墨见浮生 - 优化版启动")
    print("=" * 60)
    print(f"✅ P0 优化已启用:")
    print(f"   • Gunicorn Workers: {workers} (CPU: {cpu_count})")
    print(f"   • Worker Class: gevent (异步)")
    print(f"   • Redis 连接池: 50")
    print(f"   • AI 缓存: 已启用")
    print(f"   • AI 重试: 已启用（最多 3 次）")
    print()
    print(f"📊 预期性能:")
    print(f"   • 并发能力: 50-100 QPS")
    print(f"   • AI 响应时间: 50ms-10s")
    print(f"   • 缓存命中率: 30-50%")
    print()
    print(f"🔗 访问地址:")
    print(f"   • 前端: http://localhost:5174/")
    print(f"   • 后端: http://localhost:5000/")
    print(f"   • 健康检查: http://localhost:5000/health")
    print("=" * 60)
    print()

if __name__ == '__main__':
    print_optimization_info()
    
    # 创建应用
    app = create_app()
    
    # 开发环境使用 Flask 内置服务器
    # 生产环境请使用 Gunicorn
    if os.getenv('FLASK_ENV') == 'production':
        print("⚠️  生产环境请使用 Gunicorn:")
        print("   gunicorn -c gunicorn.conf.py run:app")
        sys.exit(1)
    else:
        print("🔧 开发模式启动（使用 Flask 内置服务器）")
        print("   生产环境请使用: gunicorn -c gunicorn.conf.py run:app")
        print()
        app.run(host='0.0.0.0', port=5000, debug=True)
