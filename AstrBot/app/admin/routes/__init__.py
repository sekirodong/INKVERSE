"""
Admin API routes.

This module contains all API route handlers for the admin system.
"""

from flask import Flask
from .auth import auth_bp
from .users import users_bp
from .roles import roles_bp
from .permissions import permissions_bp
from .dictionary import dictionary_bp
from .audit import audit_bp
from .announcement import announcement_bp

def register_admin_routes(app: Flask):
    """
    注册所有管理后台路由
    
    Args:
        app: Flask应用实例
    """
    # 注册认证路由
    app.register_blueprint(auth_bp)
    
    # 注册用户管理路由
    app.register_blueprint(users_bp)
    
    # 注册角色管理路由
    app.register_blueprint(roles_bp)
    
    # 注册权限管理路由
    app.register_blueprint(permissions_bp)
    
    # 注册字典管理路由
    app.register_blueprint(dictionary_bp)
    
    # 注册审计日志路由
    app.register_blueprint(audit_bp)
    
    # 注册公告管理路由
    app.register_blueprint(announcement_bp)


__all__ = [
    'auth',
    'users',
    'roles',
    'permissions',
    'dictionary',
    'audit',
    'announcement',
    'divination',
    'matching',
    'register_admin_routes',
]

