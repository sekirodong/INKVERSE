"""
请求验证装饰器
提供 JSON 验证和认证检查
Requirements: 8.4
"""
from functools import wraps
from flask import request, jsonify
from typing import List, Optional


def validate_json(required_fields: Optional[List[str]] = None):
    """
    验证 JSON 请求体的装饰器
    
    Args:
        required_fields: 必需字段列表（可选）
        
    Returns:
        装饰器函数
        
    Example:
        @validate_json(required_fields=["email", "password"])
        def login():
            data = request.get_json()
            # data 已经验证包含 email 和 password
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # 允许 OPTIONS 请求直接通过
            if request.method == 'OPTIONS':
                return jsonify({"ok": True}), 200

            # 检查 Content-Type
            if not request.is_json:
                return jsonify({
                    "ok": False,
                    "error": "Content-Type 必须是 application/json",
                    "error_code": "INVALID_CONTENT_TYPE"
                }), 400
            
            # 获取 JSON 数据
            data = request.get_json()
            if not data:
                return jsonify({
                    "ok": False,
                    "error": "缺少请求数据",
                    "error_code": "MISSING_DATA"
                }), 400
            
            # 检查必需字段
            if required_fields:
                missing = [field for field in required_fields if field not in data]
                if missing:
                    return jsonify({
                        "ok": False,
                        "error": f"缺少必要参数: {', '.join(missing)}",
                        "error_code": "MISSING_PARAMETER"
                    }), 400
            
            return f(*args, **kwargs)
        return wrapper
    return decorator


def require_auth(f):
    """
    要求认证的装饰器
    
    验证用户是否已登录，如果已登录则将 user 对象传递给路由函数
    支持两种认证方式：
    1. Cookie中的session_token
    2. Authorization header中的Bearer token
    
    Example:
        @require_auth
        def get_profile(user):
            # user 对象已经通过认证
            return jsonify({"user": user.to_dict()})
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        # 允许 OPTIONS 请求直接通过（用于 CORS 预检）
        if request.method == 'OPTIONS':
            return jsonify({"ok": True}), 200

        from app.services.auth_service import AuthService
        
        # 尝试从多个来源获取 token
        token = None
        
        # 1. 从 Cookie 获取 token
        token = request.cookies.get('session_token')
        
        # 2. 从 Authorization header 获取 token
        if not token:
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header[7:]  # 移除 "Bearer " 前缀
        
        if not token:
            return jsonify({
                "ok": False,
                "error": "未登录",
                "error_code": "UNAUTHORIZED"
            }), 401
        
        # 验证 token
        user = AuthService.verify_token(token)
        if not user:
            return jsonify({
                "ok": False,
                "error": "会话已过期",
                "error_code": "UNAUTHORIZED"
            }), 401
        
        # 将用户对象传递给路由函数
        return f(user=user, *args, **kwargs)
    return wrapper


def require_admin(f):
    """
    要求管理员身份的装饰器
    先通过 require_auth 校验登录，再检查 user.is_admin。
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.method == 'OPTIONS':
            return jsonify({"ok": True}), 200

        from app.services.auth_service import AuthService

        token = request.cookies.get('session_token')
        if not token:
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header[7:]

        if not token:
            return jsonify({
                "ok": False,
                "error": "未登录",
                "error_code": "UNAUTHORIZED"
            }), 401

        user = AuthService.verify_token(token)
        if not user:
            return jsonify({
                "ok": False,
                "error": "会话已过期",
                "error_code": "UNAUTHORIZED"
            }), 401

        if not getattr(user, 'is_admin', False):
            return jsonify({
                "ok": False,
                "error": "无权访问此资源",
                "error_code": "FORBIDDEN"
            }), 403

        return f(user=user, *args, **kwargs)
    return wrapper
