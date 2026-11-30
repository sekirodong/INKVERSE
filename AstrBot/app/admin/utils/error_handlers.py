"""
全局异常处理器
Global Error Handlers

统一处理各种异常并返回标准格式的错误响应
"""

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError
import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """验证错误"""
    pass


class AuthenticationError(Exception):
    """认证错误"""
    pass


class PermissionError(Exception):
    """权限错误"""
    pass


class NotFoundError(Exception):
    """资源不存在错误"""
    pass


def register_error_handlers(app: Flask):
    """
    注册全局错误处理器
    
    Args:
        app: Flask应用实例
    """
    
    @app.errorhandler(ValidationError)
    def handle_validation_error(e):
        """处理验证错误 → 400"""
        return jsonify({
            'ok': False,
            'error': str(e),
            'error_code': 'VALIDATION_ERROR'
        }), 400
    
    @app.errorhandler(AuthenticationError)
    def handle_authentication_error(e):
        """处理认证错误 → 401"""
        return jsonify({
            'ok': False,
            'error': str(e),
            'error_code': 'AUTHENTICATION_ERROR'
        }), 401
    
    @app.errorhandler(PermissionError)
    def handle_permission_error(e):
        """处理权限错误 → 403"""
        return jsonify({
            'ok': False,
            'error': str(e),
            'error_code': 'PERMISSION_ERROR'
        }), 403
    
    @app.errorhandler(NotFoundError)
    def handle_not_found_error(e):
        """处理资源不存在错误 → 404"""
        return jsonify({
            'ok': False,
            'error': str(e),
            'error_code': 'NOT_FOUND'
        }), 404
    
    @app.errorhandler(404)
    def handle_404(e):
        """处理404错误"""
        return jsonify({
            'ok': False,
            'error': '请求的资源不存在',
            'error_code': 'NOT_FOUND'
        }), 404
    
    @app.errorhandler(405)
    def handle_405(e):
        """处理405错误（方法不允许）"""
        return jsonify({
            'ok': False,
            'error': '不支持的HTTP方法',
            'error_code': 'METHOD_NOT_ALLOWED'
        }), 405
    
    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(e):
        """处理数据库错误 → 500"""
        logger.error(f"Database error: {e}", exc_info=True)
        return jsonify({
            'ok': False,
            'error': '数据库操作失败',
            'error_code': 'DATABASE_ERROR'
        }), 500
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        """处理HTTP异常"""
        return jsonify({
            'ok': False,
            'error': e.description,
            'error_code': 'HTTP_ERROR'
        }), e.code
    
    @app.errorhandler(Exception)
    def handle_generic_error(e):
        """处理所有未捕获的异常 → 500"""
        logger.error(f"Unhandled exception: {e}", exc_info=True)
        return jsonify({
            'ok': False,
            'error': '服务器内部错误',
            'error_code': 'INTERNAL_SERVER_ERROR'
        }), 500
