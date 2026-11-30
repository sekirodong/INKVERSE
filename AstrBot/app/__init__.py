from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

from flask import Flask
from flask_cors import CORS
from app.extensions import db, migrate, jwt
from app.config import Config
import redis
import logging

logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """
    Application factory.

    - 初始化 Flask 實例
    - 加載配置（從 Config 類）
    - 綁定擴展（db / migrate）
    - 註冊 Blueprint
    - 配置日志系统
    """
    app = Flask(__name__)

    # 從 Config 類加載配置
    app.config.from_object(Config)

    # 配置日志系统
    from app.logging_config import configure_logging
    configure_logging(app)

    # 初始化擴展
    db.init_app(app)
    migrate.init_app(app, db)
    
    # 初始化 JWT
    jwt.init_app(app)
    
    # 配置 JWT 回调函数
    configure_jwt_callbacks(app)
    
    # 配置 CORS（允许前端跨域访问）
    # 从配置中读取允许的域名列表
    cors_origins = app.config.get('CORS_ORIGINS', [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080"
    ])
    
    logger.info(f"CORS configured for origins: {cors_origins}")
    
    CORS(app, 
         origins=cors_origins,
         supports_credentials=True,
         allow_headers=["Content-Type", "Authorization", "X-API-KEY"],
         methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    
    # 初始化 Redis
    try:
        import app.extensions as ext
        client = redis.from_url(
            app.config['REDIS_URL'],
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5
        )
        # Test connection
        client.ping()
        # Set both the container and module-level variable
        ext.redis_client_container.client = client
        ext.redis_client = client
        logger.info("Redis connection established successfully")
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Will operate in database-only mode.")
        import app.extensions as ext
        ext.redis_client_container.client = None
        ext.redis_client = None

    # 註冊 Blueprint
    from app.routes.status import status_bp
    from app.routes.auth import auth_bp as user_auth_bp  # 用户认证
    from app.routes.conversation import conversation_bp
    from app.routes.metaphysics import metaphysics_bp
    from app.routes.tarot import tarot_bp
    from app.routes.fortune import fortune_bp
    from app.routes.tarot_session import tarot_session_bp
    from app.routes.soul_report import soul_report_bp
    from app.routes.peach_blossom import peach_blossom_bp
    from app.routes.ai_routes import ai_routes_bp
    from app.routes.notification import notification_bp
    from app.routes.ink_coin import ink_coin_bp  # 墨币路由
    from app.routes.payment import payment_bp  # 支付路由
    from app.routes.tarot_history_routes import tarot_history_bp  # 塔罗历史
    from app.routes.matching_routes import matching_routes_bp    # 桃花谭匹配
    from app.routes.peer_chat_routes import peer_chat_bp         # 端对端聊天
    from app.admin import (
        admin_bp, 
        auth_bp as admin_auth_bp,
        users_bp,
        roles_bp,
        permissions_bp,
        dictionary_bp,
        audit_bp,
        divination_bp,
        matching_bp,
        announcement_bp
    )  # 管理后台路由

    app.register_blueprint(status_bp)
    app.register_blueprint(user_auth_bp)
    app.register_blueprint(conversation_bp)
    app.register_blueprint(metaphysics_bp)
    app.register_blueprint(tarot_bp)
    app.register_blueprint(fortune_bp)
    app.register_blueprint(tarot_session_bp)
    app.register_blueprint(soul_report_bp)
    app.register_blueprint(peach_blossom_bp)
    app.register_blueprint(ai_routes_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(ink_coin_bp)  # 注册墨币路由
    app.register_blueprint(payment_bp)  # 注册支付路由
    app.register_blueprint(tarot_history_bp)      # 注册塔罗历史路由
    app.register_blueprint(matching_routes_bp)    # 注册桃花谭匹配路由
    app.register_blueprint(peer_chat_bp)          # 注册端对端聊天路由
    app.register_blueprint(admin_bp)  # 注册管理后台路由
    app.register_blueprint(admin_auth_bp)  # 注册管理后台认证路由
    app.register_blueprint(users_bp)  # 注册用户管理路由
    app.register_blueprint(roles_bp)  # 注册角色管理路由
    app.register_blueprint(permissions_bp)  # 注册权限管理路由
    app.register_blueprint(dictionary_bp)  # 注册字典管理路由
    app.register_blueprint(audit_bp)  # 注册审计日志路由
    app.register_blueprint(divination_bp)  # 注册占卜管理路由
    app.register_blueprint(matching_bp)  # 注册匹配管理路由
    app.register_blueprint(announcement_bp)  # 注册系统通告路由

    # 注册管理后台全局错误处理器
    from app.admin.utils.error_handlers import register_error_handlers as register_admin_error_handlers
    register_admin_error_handlers(app)
    
    # 注册全局错误处理器
    register_error_handlers(app)

    logger.info("Application initialized successfully")

    return app


def register_error_handlers(app: Flask):
    """
    注册全局错误处理器
    Requirements: 8.3
    """
    from flask import jsonify
    from werkzeug.exceptions import HTTPException
    
    @app.errorhandler(400)
    def bad_request(e):
        """处理 400 Bad Request 错误"""
        return jsonify({
            "ok": False,
            "error": str(e.description) if hasattr(e, 'description') and e.description else "请求参数错误",
            "error_code": "BAD_REQUEST"
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(e):
        """处理 401 Unauthorized 错误"""
        return jsonify({
            "ok": False,
            "error": "未登录或会话已过期",
            "error_code": "UNAUTHORIZED"
        }), 401
    
    @app.errorhandler(403)
    def forbidden(e):
        """处理 403 Forbidden 错误"""
        return jsonify({
            "ok": False,
            "error": "无权访问此资源",
            "error_code": "FORBIDDEN"
        }), 403
    
    @app.errorhandler(404)
    def not_found(e):
        """处理 404 Not Found 错误"""
        return jsonify({
            "ok": False,
            "error": "资源不存在",
            "error_code": "NOT_FOUND"
        }), 404
    
    @app.errorhandler(500)
    def internal_error(e):
        """处理 500 Internal Server Error 错误"""
        logger.error(f"Internal server error: {e}", exc_info=True)
        return jsonify({
            "ok": False,
            "error": "服务器内部错误，请稍后重试",
            "error_code": "INTERNAL_ERROR"
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        """处理所有未捕获的异常"""
        # 如果是 HTTP 异常，让其他处理器处理
        if isinstance(e, HTTPException):
            return e
        
        # 记录未捕获的异常
        logger.error(f"Unhandled exception: {e}", exc_info=True)
        return jsonify({
            "ok": False,
            "error": "服务器内部错误",
            "error_code": "INTERNAL_ERROR"
        }), 500


def configure_jwt_callbacks(app: Flask):
    """
    配置 JWT 回调函数
    Requirements: 1.2, 1.3, 1.5
    """
    from flask import jsonify
    from flask_jwt_extended import get_jwt
    from app.admin.utils.jwt_utils import JWTUtils
    
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload: dict) -> bool:
        """检查 token 是否在黑名单中"""
        jti = jwt_payload.get("jti")
        return JWTUtils.is_token_blacklisted(jti) if jti else False
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        """处理过期的 token"""
        return jsonify({
            "ok": False,
            "error": "令牌已过期",
            "error_code": "TOKEN_EXPIRED"
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        """处理无效的 token"""
        return jsonify({
            "ok": False,
            "error": "无效的令牌",
            "error_code": "INVALID_TOKEN"
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        """处理缺少 token"""
        return jsonify({
            "ok": False,
            "error": "缺少认证令牌",
            "error_code": "MISSING_TOKEN"
        }), 401
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        """处理被撤销的 token"""
        return jsonify({
            "ok": False,
            "error": "令牌已被撤销",
            "error_code": "TOKEN_REVOKED"
        }), 401


