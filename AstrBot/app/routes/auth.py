"""
认证路由
处理用户注册、登录、登出
支持邮箱验证码和图形验证码
Requirements: 8.2, 8.3, 8.4
"""
from flask import Blueprint, request, make_response as flask_make_response, current_app
from app.services.auth_service import AuthService
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import validate_json, require_auth

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _set_session_cookie(response, token: str) -> None:
    """统一设置 session_token Cookie：生产环境强制 secure=True"""
    response.set_cookie(
        'session_token',
        token,
        path='/',
        httponly=True,
        secure=current_app.config.get('SESSION_COOKIE_SECURE', False),
        samesite=current_app.config.get('SESSION_COOKIE_SAMESITE', 'Lax'),
        max_age=86400,
    )

@auth_bp.route("/captcha", methods=["GET"])
def get_captcha():
    """获取图形验证码"""
    try:
        captcha_id, image_base64, plain_code = AuthService.generate_captcha()

        data = {"captcha_id": captcha_id}

        if image_base64:
            data["image"] = image_base64
        else:
            # 开发模式下返回明文验证码
            data["code"] = plain_code

        return make_success_response(data=data)
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Captcha generation failed: {e}", exc_info=True)
        return make_error_response("验证码生成失败，请稍后重试", status_code=500)


@auth_bp.route("/send-code", methods=["POST"])
@validate_json(required_fields=["email"])
def send_email_code():
    """发送邮箱验证码"""
    data = request.get_json()
    
    email = data.get("email")
    purpose = data.get("purpose", "register")
    captcha_id = data.get("captcha_id")
    captcha_code = data.get("captcha_code")
    
    # 验证图形验证码
    if captcha_id and captcha_code:
        success, error = AuthService.verify_captcha(captcha_id, captcha_code)
        if not success:
            return make_error_response(error, error_code="CAPTCHA_INVALID")
    
    # 发送邮箱验证码
    success, error = AuthService.send_email_code(email, purpose)
    
    if not success:
        return make_error_response(error, error_code="EMAIL_SEND_FAILED")
    
    return make_success_response(message="验证码已发送到您的邮箱")


@auth_bp.route("/register", methods=["POST"])
@validate_json(required_fields=["email", "password", "username", "email_code"])
def register():
    """用户注册"""
    data = request.get_json()
    
    email = data.get("email")
    password = data.get("password")
    username = data.get("username")
    email_code = data.get("email_code")
    captcha_id = data.get("captcha_id")
    captcha_code = data.get("captcha_code")
    
    # 注册用户
    user, error = AuthService.register_user(
        email=email,
        password=password,
        username=username,
        email_code=email_code,
        captcha_id=captcha_id,
        captcha_code=captcha_code
    )
    
    if error:
        return make_error_response(error, error_code="REGISTRATION_FAILED")
    
    # 注册成功后立即创建墨币账户（赠送200墨币），避免懒加载导致用户看不到余额
    try:
        from app.services.ink_coin_service import InkCoinService
        InkCoinService.get_or_create_account(user.id)
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning(f"Failed to create ink coin account for user {user.id}: {e}")
    
    # 🔥 注册成功后自动创建会话（与登录流程一致），避免注册后需要重新登录
    import secrets
    import json
    from datetime import datetime, timedelta
    from app.utils.cache_keys import CacheKeys
    from app.extensions import redis_client
    
    token = secrets.token_urlsafe(32)
    session_data = {
        'user_id': user.id,
        'email': user.email,
        'username': user.username,
        'created_at': datetime.utcnow().isoformat()
    }
    
    try:
        redis_key = CacheKeys.user_session(token)
        redis_client.setex(
            redis_key,
            AuthService.SESSION_TTL,
            json.dumps(session_data)
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Redis session storage failed after registration: {e}")
        return make_error_response(
            "注册成功但登录服务暂时不可用，请稍后手动登录",
            error_code="SESSION_UNAVAILABLE",
            status_code=503,
        )
    
    # 更新最后登录时间
    user.update_last_login()
    
    # 创建响应（包含 token + 设置 Cookie）
    response_data, status_code = make_success_response(
        data={"user": user.to_dict(), "token": token},
        message="注册成功",
        status_code=201
    )
    
    response = flask_make_response(response_data)
    response.status_code = status_code
    _set_session_cookie(response, token)

    return response


@auth_bp.route("/login", methods=["POST"])
@validate_json(required_fields=["email", "password"])
def login():
    """用户登录（密码方式）"""
    data = request.get_json()
    
    email = data.get("email")
    password = data.get("password")
    captcha_id = data.get("captcha_id")
    captcha_code = data.get("captcha_code")
    
    # 登录
    user, token, error = AuthService.login_user(
        email=email,
        password=password,
        captcha_id=captcha_id,
        captcha_code=captcha_code
    )
    
    if error:
        return make_error_response(error, error_code="LOGIN_FAILED", status_code=401)
    
    # 创建响应
    response_data, status_code = make_success_response(
        data={"user": user.to_dict(), "token": token},
        message="登录成功"
    )
    
    # 设置 HttpOnly Cookie（更安全）
    response = flask_make_response(response_data)
    response.status_code = status_code
    _set_session_cookie(response, token)

    return response


@auth_bp.route("/login/email-code", methods=["POST"])
@validate_json(required_fields=["email", "email_code"])
def login_with_email_code():
    """用户登录（邮箱验证码方式）"""
    data = request.get_json()
    
    email = data.get("email")
    email_code = data.get("email_code")
    captcha_id = data.get("captcha_id")
    captcha_code = data.get("captcha_code")
    
    # 使用邮箱验证码登录
    user, token, error = AuthService.login_with_email_code(
        email=email,
        email_code=email_code,
        captcha_id=captcha_id,
        captcha_code=captcha_code
    )
    
    if error:
        return make_error_response(error, error_code="LOGIN_FAILED", status_code=401)
    
    # 创建响应
    response_data, status_code = make_success_response(
        data={"user": user.to_dict(), "token": token},
        message="登录成功"
    )
    
    # 设置 HttpOnly Cookie（更安全）
    response = flask_make_response(response_data)
    response.status_code = status_code
    _set_session_cookie(response, token)

    return response


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """用户登出"""
    token = request.cookies.get('session_token')
    
    if token:
        AuthService.logout_user(token)
    
    response_data, status_code = make_success_response(message="登出成功")
    response = flask_make_response(response_data)
    response.status_code = status_code
    
    # 清除 Cookie
    response.set_cookie(
        'session_token',
        '',
        path='/',
        expires=0,
        httponly=True,
        secure=current_app.config.get('SESSION_COOKIE_SECURE', False),
        samesite=current_app.config.get('SESSION_COOKIE_SAMESITE', 'Lax'),
    )
    
    return response


@auth_bp.route("/me", methods=["GET"])
@require_auth
def get_current_user(user):
    """获取当前登录用户信息"""
    return make_success_response(data={"user": user.to_dict()})


@auth_bp.route("/reset-password", methods=["POST"])
@validate_json(required_fields=["email", "email_code", "new_password"])
def reset_password():
    """
    密码重置：邮箱 + 验证码（purpose=reset）+ 新密码
    成功后吊销该用户已有的所有会话。
    """
    data = request.get_json()
    email = data.get("email")
    email_code = data.get("email_code")
    new_password = data.get("new_password")
    captcha_id = data.get("captcha_id")
    captcha_code = data.get("captcha_code")

    if captcha_id and captcha_code:
        success, error = AuthService.verify_captcha(captcha_id, captcha_code)
        if not success:
            return make_error_response(error, error_code="CAPTCHA_INVALID")

    success, error = AuthService.reset_password(email, email_code, new_password)
    if not success:
        return make_error_response(error, error_code="RESET_FAILED")

    return make_success_response(message="密码重置成功，请使用新密码登录")


@auth_bp.route("/verify", methods=["GET"])
def verify_session():
    """验证会话是否有效"""
    token = request.cookies.get('session_token')
    
    if not token:
        return make_success_response(data={"authenticated": False})
    
    user = AuthService.verify_token(token)
    
    if not user:
        return make_success_response(data={"authenticated": False})
    
    return make_success_response(data={
        "authenticated": True,
        "user": user.to_dict()
    })
