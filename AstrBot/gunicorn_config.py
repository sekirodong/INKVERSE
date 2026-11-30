# -*- coding: utf-8 -*-
"""
Gunicorn配置文件
用于生产环境部署
"""

import multiprocessing
import os

# 服务器套接字
bind = "0.0.0.0:5000"
backlog = 2048

# 工作进程
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# 进程命名
proc_name = "astrbot_admin"

# 日志
accesslog = "logs/gunicorn_access.log"
errorlog = "logs/gunicorn_error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# 进程管理
daemon = False
pidfile = "gunicorn.pid"
umask = 0
user = None
group = None
tmp_upload_dir = None

# SSL (如果需要)
# keyfile = "/path/to/keyfile"
# certfile = "/path/to/certfile"

# 服务器机制
preload_app = True
reload = False
reload_engine = "auto"

# 钩子函数
def on_starting(server):
    """服务器启动时调用"""
    print("Gunicorn服务器正在启动...")

def on_reload(server):
    """配置重载时调用"""
    print("Gunicorn配置已重载")

def when_ready(server):
    """服务器准备就绪时调用"""
    print("Gunicorn服务器已就绪")

def pre_fork(server, worker):
    """工作进程fork之前调用"""
    pass

def post_fork(server, worker):
    """工作进程fork之后调用"""
    print(f"工作进程 {worker.pid} 已启动")

def pre_exec(server):
    """在新的主进程执行之前调用"""
    print("Forked child, re-executing.")

def worker_int(worker):
    """工作进程收到SIGINT或SIGQUIT信号时调用"""
    print(f"工作进程 {worker.pid} 收到中断信号")

def worker_abort(worker):
    """工作进程收到SIGABRT信号时调用"""
    print(f"工作进程 {worker.pid} 异常终止")
