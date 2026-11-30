# Gunicorn 配置 - 优化版
# 根据技术审查报告优化（2026-03-19）

import multiprocessing
import os

# 动态计算 workers 数量（推荐公式：CPU 核心数 * 2 + 1）
cpu_count = multiprocessing.cpu_count()
workers = int(os.getenv('GUNICORN_WORKERS', cpu_count * 2 + 1))

# 使用 gthread 异步 worker 处理 I/O 密集型任务，避免 gevent 的 SSL 递归问题
worker_class = 'gthread'
threads = 4
worker_connections = 1000  # 每个 worker 可处理 1000 个并发连接

bind = "0.0.0.0:5000"
timeout = 120
keepalive = 5

# 优雅重启 - 防止内存泄漏
max_requests = 1000  # 处理 1000 个请求后重启 worker
max_requests_jitter = 50  # 添加随机抖动，避免所有 worker 同时重启

# 日志配置
accesslog = '-'  # 输出到 stdout
errorlog = '-'   # 输出到 stderr
loglevel = 'info'

# 预加载应用，减少内存占用
preload_app = True

# 性能优化
# 预期提升：并发能力从 ~0.4 QPS 提升至 50-100 QPS（提升 125-250 倍）
