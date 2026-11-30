# -*- coding: utf-8 -*-
"""
Admin Authentication Service

Provides authentication functionality for admin users including login,
token refresh, logout, and account lockout mechanism.

Requirements: 1.1, 1.2, 1.4, 1.5, 1.6
"""

from typing import Tuple, Optional, Dict
from datetime import datetime
from app.admin.models.admin_user import AdminUser
from app.extensions import db
import app.extensions as ext
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from flask import request
import logging

logger = logging.getLogger(__name__)


class AdminAuthService:
    """Admin authentication service with account lockout mechanism."""
    
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = 900
    ATTEMPT_WINDOW = 900
    
    @staticmethod
    def _get_redis_key_attempts(username: str) -> str:
        return f"login_attempts:{username}"
    
    @staticmethod
    def _get_redis_key_locked(username: str) -> str:
        return f"login_locked:{username}"
    
    @staticmethod
    def _is_account_locked(username: str) -> bool:
        redis_client = ext.redis_client
        if not redis_client:
            return False
        lock_key = AdminAuthService._get_redis_key_locked(username)
        return redis_client.exists(lock_key) > 0
    
    @staticmethod
    def _increment_failed_attempts(username: str) -> int:
        redis_client = ext.redis_client
        if not redis_client:
            return 0
        attempts_key = AdminAuthService._get_redis_key_attempts(username)
        attempts = redis_client.incr(attempts_key)
        if attempts == 1:
            redis_client.expire(attempts_key, AdminAuthService.ATTEMPT_WINDOW)
        if attempts >= AdminAuthService.MAX_LOGIN_ATTEMPTS:
            lock_key = AdminAuthService._get_redis_key_locked(username)
            redis_client.setex(lock_key, AdminAuthService.LOCKOUT_DURATION, '1')
            logger.warning(f"Account locked due to {attempts} failed attempts: {username}")
        return attempts
    
    @staticmethod
    def _reset_failed_attempts(username: str) -> None:
        redis_client = ext.redis_client
        if not redis_client:
            return
        attempts_key = AdminAuthService._get_redis_key_attempts(username)
        redis_client.delete(attempts_key)
    
    @staticmethod
    def login(username: str, password: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        from app.admin.services.audit_service import AuditService
        try:
            if AdminAuthService._is_account_locked(username):
                logger.warning(f"Login attempt for locked account: {username}")
                AuditService.log(user_id=0, username=username, operation='login', resource_type='auth', status='failure', error_message="账户已被锁定", request=request)
                return None, None, "账户已被锁定，请15分钟后重试"
            user = AdminUser.query.filter_by(username=username, is_deleted=False).first()
            if not user:
                AdminAuthService._increment_failed_attempts(username)
                AuditService.log(user_id=0, username=username, operation='login', resource_type='auth', status='failure', error_message="用户名或密码错误", request=request)
                return None, None, "用户名或密码错误"
            if not user.is_active:
                AuditService.log(user_id=user.id, username=username, operation='login', resource_type='auth', status='failure', error_message="账户已被禁用", request=request)
                return None, None, "账户已被禁用"
            if not user.check_password(password):
                attempts = AdminAuthService._increment_failed_attempts(username)
                remaining = AdminAuthService.MAX_LOGIN_ATTEMPTS - attempts
                error_msg = f"用户名或密码错误，还剩{remaining}次尝试机会" if remaining > 0 else "登录失败次数过多，账户已被锁定15分钟"
                AuditService.log(user_id=user.id, username=username, operation='login', resource_type='auth', status='failure', error_message=error_msg, request=request)
                return None, None, error_msg
            AdminAuthService._reset_failed_attempts(username)
            user_id_str = str(user.id)
            access_token = create_access_token(identity=user_id_str, additional_claims={'username': user.username, 'email': user.email})
            refresh_token = create_refresh_token(identity=user_id_str)
            AuditService.log(user_id=user.id, username=username, operation='login', resource_type='auth', status='success', request=request)
            logger.info(f"Successful login: {username}")
            return access_token, refresh_token, None
        except Exception as e:
            logger.error(f"Login error for {username}: {str(e)}", exc_info=True)
            try:
                AuditService.log(user_id=0, username=username, operation='login', resource_type='auth', status='failure', error_message=str(e), request=request)
            except:
                pass
            return None, None, "登录失败，请稍后重试"
    
    @staticmethod
    def refresh_token(refresh_token: str) -> Tuple[Optional[str], Optional[str]]:
        try:
            if AdminAuthService._is_token_blacklisted(refresh_token):
                return None, "令牌已失效"
            decoded = decode_token(refresh_token)
            user_id = decoded['sub']
            user = AdminUser.query.filter_by(id=user_id, is_deleted=False, is_active=True).first()
            if not user:
                return None, "用户不存在或已被禁用"
            user_id_str = str(user.id)
            access_token = create_access_token(identity=user_id_str, additional_claims={'username': user.username, 'email': user.email})
            logger.info(f"Token refreshed for user: {user.username}")
            return access_token, None
        except Exception as e:
            logger.error(f"Token refresh error: {str(e)}", exc_info=True)
            return None, "令牌刷新失败"
    
    @staticmethod
    def logout(access_jti: str, refresh_token_str: Optional[str] = None) -> None:
        """
        Blacklist the current access token JTI and optionally the refresh token.
        access_jti: the JTI from get_jwt() in the route
        refresh_token_str: the full refresh token string (if provided by client)
        """
        try:
            # Blacklist access token by JTI (using JWT_ACCESS_TOKEN_EXPIRES as TTL)
            from flask import current_app
            from datetime import datetime
            access_ttl = int(current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES').total_seconds())
            AdminAuthService._blacklist_jti(access_jti, access_ttl)
            # Blacklist refresh token by decoding it to get its JTI
            if refresh_token_str:
                AdminAuthService._blacklist_token(refresh_token_str)
            logger.info("User logged out successfully")
        except Exception as e:
            logger.error(f"Logout error: {str(e)}", exc_info=True)
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict]:
        try:
            decoded = decode_token(token)
            redis_client = ext.redis_client
            jti = decoded.get('jti')
            if jti and redis_client:
                blacklist_key = f"jwt:blacklist:{jti}"
                is_blacklisted = redis_client.exists(blacklist_key) > 0
                if is_blacklisted:
                    logger.debug(f"Token JTI {jti} is blacklisted")
                    return None
            return decoded
        except Exception as e:
            logger.debug(f"Token verification failed: {str(e)}")
            return None
    
    @staticmethod
    def _blacklist_jti(jti: str, ttl_seconds: int = 3600) -> None:
        """Blacklist a token by its JTI directly (used when we already have the decoded JTI)."""
        redis_client = ext.redis_client
        if not redis_client:
            logger.warning("Redis client not available, cannot blacklist JTI")
            return
        try:
            blacklist_key = f"jwt:blacklist:{jti}"
            redis_client.setex(blacklist_key, ttl_seconds, '1')
            logger.info(f"JTI {jti} added to blacklist, TTL: {ttl_seconds}")
        except Exception as e:
            logger.error(f"Error blacklisting JTI: {str(e)}", exc_info=True)

    @staticmethod
    def _blacklist_token(token: str) -> None:
        redis_client = ext.redis_client
        if not redis_client:
            logger.warning("Redis client not available, cannot blacklist token")
            return
        try:
            decoded = decode_token(token)
            jti = decoded.get('jti')
            if not jti:
                logger.warning("Token does not have JTI, cannot blacklist")
                return
            exp_timestamp = decoded['exp']
            now = datetime.utcnow().timestamp()
            ttl = int(exp_timestamp - now)
            logger.info(f"Blacklisting token JTI: {jti}, TTL: {ttl}")
            if ttl > 0:
                blacklist_key = f"jwt:blacklist:{jti}"
                redis_client.setex(blacklist_key, ttl, '1')
                logger.info(f"Token JTI {jti} added to blacklist")
            else:
                logger.warning(f"Token already expired, TTL: {ttl}")
        except Exception as e:
            logger.error(f"Error blacklisting token: {str(e)}", exc_info=True)
    
    @staticmethod
    def _is_token_blacklisted(token: str) -> bool:
        redis_client = ext.redis_client
        if not redis_client:
            return False
        try:
            decoded = decode_token(token)
            jti = decoded.get('jti')
            if not jti:
                return False
            blacklist_key = f"jwt:blacklist:{jti}"
            is_blacklisted = redis_client.exists(blacklist_key) > 0
            if is_blacklisted:
                logger.debug(f"Token JTI {jti} is blacklisted")
            return is_blacklisted
        except Exception as e:
            logger.debug(f"Error checking blacklist: {str(e)}")
            return False

    @staticmethod
    def get_user_info(user_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            user = db.session.query(AdminUser).filter_by(id=user_id, is_deleted=False).first()
            if not user:
                return None, "用户不存在"
            if not user.is_active:
                return None, "用户已被禁用"
            from app.admin.services.rbac_service import RBACService
            roles = [role.name for role in user.roles if not role.is_deleted]
            permissions = RBACService.get_user_permissions(user_id)
            user_info = {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'is_active': user.is_active,
                'roles': roles,
                'permissions': permissions,
                'created_at': user.created_at.isoformat() if user.created_at else None,
                'updated_at': user.updated_at.isoformat() if user.updated_at else None
            }
            return user_info, None
        except Exception as e:
            logger.error(f"Error getting user info: {e}", exc_info=True)
            return None, f"获取用户信息失败: {str(e)}"
