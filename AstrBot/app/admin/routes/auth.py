"""
管理后台认证路由
Admin Authentication Routes

提供管理员登录、登出、令牌刷新等认证相关API
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app.admin.services.admin_auth_service import AdminAuthService
from app.admin.utils.decorators import audit_log
import logging

logger = logging.getLogger(__name__)

# 创建蓝图
auth_bp = Blueprint('admin_auth', __name__, url_prefix='/api/admin/auth')


@auth_bp.route('/login', methods=['POST'])
@audit_log('login', 'admin_user')
def login():
    """
    管理员登录
    
    POST /api/admin/auth/login
    
    Request Body:
    {
        "username": "admin",
        "password": "password123"
    }
    
    Response:
    {
        "ok": true,
        "data": {
            "access_token": "eyJ...",
            "refresh_token": "eyJ...",
            "user": {
                "id": 1,
                "username": "admin",
                "email": "admin@example.com"
            }
        }
    }
    """
    try:
        data = request.get_json(force=True)
    except Exception as e:
        return jsonify({
            'ok': False,
            'error': f'无效的JSON格式: {str(e)}',
            'error_code': 'INVALID_JSON'
        }), 400
    
    if not data or not isinstance(data, dict):
        return jsonify({
            'ok': False,
            'error': '请求体必须是有效的JSON对象',
            'error_code': 'INVALID_REQUEST'
        }), 400
    
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({
            'ok': False,
            'error': '用户名和密码不能为空',
            'error_code': 'MISSING_CREDENTIALS'
        }), 400
    
    # 调用认证服务
    access_token, refresh_token, error = AdminAuthService.login(
        username, password
    )
    
    if error:
        return jsonify({
            'ok': False,
            'error': error,
            'error_code': 'LOGIN_FAILED'
        }), 401
    
    # Get user info after successful login
    from app.admin.models.admin_user import AdminUser
    user = AdminUser.query.filter_by(username=username, is_deleted=False).first()
    
    return jsonify({
        'ok': True,
        'data': {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_active': user.is_active
            }
        }
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    刷新访问令牌
    
    POST /api/admin/auth/refresh
    
    Headers:
        Authorization: Bearer <refresh_token>
    
    Response:
    {
        "ok": true,
        "data": {
            "access_token": "eyJ..."
        }
    }
    """
    # 从刷新令牌中获取用户ID
    user_id = get_jwt_identity()
    
    # 生成新的访问令牌
    new_access_token, error = AdminAuthService.refresh_token(user_id)
    
    if error:
        return jsonify({
            'ok': False,
            'error': error,
            'error_code': 'REFRESH_FAILED'
        }), 401
    
    return jsonify({
        'ok': True,
        'data': {
            'access_token': new_access_token
        }
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
@audit_log('logout', 'admin_user')
def logout():
    """
    管理员登出
    
    POST /api/admin/auth/logout
    
    Headers:
        Authorization: Bearer <access_token>
    
    Request Body (optional):
    {
        "refresh_token": "eyJ..."
    }
    
    Response:
    {
        "ok": true,
        "message": "登出成功"
    }
    """
    # 获取当前访问令牌的JTI（用于黑名单）
    jwt_data = get_jwt()
    access_jti = jwt_data.get('jti', '')
    
    # 获取刷新令牌（如果提供）
    try:
        data = request.get_json(force=True) or {}
    except:
        data = {}
    refresh_token_str = data.get('refresh_token')
    
    # 调用登出服务（黑名单当前 JTI 及刷新令牌）
    try:
        AdminAuthService.logout(access_jti, refresh_token_str)
    except Exception as e:
        logger.warning(f"Logout service error: {e}")
    
    return jsonify({
        'ok': True,
        'message': '登出成功'
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    获取当前登录用户信息
    
    GET /api/admin/auth/me
    
    Headers:
        Authorization: Bearer <access_token>
    
    Response:
    {
        "ok": true,
        "data": {
            "id": 1,
            "username": "admin",
            "email": "admin@example.com",
            "is_active": true,
            "roles": ["超级管理员"],
            "permissions": ["user:read", "user:create", ...]
        }
    }
    """
    user_id = get_jwt_identity()
    
    # 获取用户信息
    user, error = AdminAuthService.get_user_info(user_id)
    
    if error:
        return jsonify({
            'ok': False,
            'error': error,
            'error_code': 'USER_NOT_FOUND'
        }), 404
    
    return jsonify({
        'ok': True,
        'data': user
    }), 200
