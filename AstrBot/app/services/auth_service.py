"""
认证服务
处理用户注册、登录、会话管理
支持邮箱验证码和图形验证码
"""
import secrets
import json
import uuid
import io
import random
import logging
from datetime import datetime, timedelta
from app.extensions import db, redis_client
from flask_jwt_extended import create_access_token
from app.models.user import User, EmailVerification, CaptchaRecord
from app.utils.cache_keys import CacheKeys

logger = logging.getLogger(__name__)


class AuthService:
    """认证服务类"""

    SESSION_TTL = 86400  # 24小时
    EMAIL_CODE_TTL = 300  # 邮箱验证码5分钟有效
    CAPTCHA_TTL = 300  # 图形验证码5分钟有效
    EMAIL_CODE_MAX_ATTEMPTS = 5  # 邮箱验证码最多失败次数（单个验证码生命周期内）
    EMAIL_CODE_LOCKOUT_TTL = 900  # 失败超限后 15 分钟锁定该邮箱+purpose 组合
    TOKEN_BLACKLIST_PREFIX = "token_blacklist:"
    
    @staticmethod
    def generate_captcha():
        """
        生成图形验证码
        
        Returns:
            (captcha_id, image_base64): 验证码ID和Base64图片
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            # 如果没有PIL，返回简单文本验证码
            captcha_id = str(uuid.uuid4())
            code = CaptchaRecord.generate_code(4)
            expires_at = datetime.utcnow() + timedelta(seconds=AuthService.CAPTCHA_TTL)
            
            record = CaptchaRecord(
                captcha_id=captcha_id,
                code=code,
                expires_at=expires_at
            )
            db.session.add(record)
            db.session.commit()
            
            return captcha_id, None, code  # 返回明文验证码用于测试
        
        # 生成验证码
        captcha_id = str(uuid.uuid4())
        code = CaptchaRecord.generate_code(4)
        expires_at = datetime.utcnow() + timedelta(seconds=AuthService.CAPTCHA_TTL)
        
        # 创建图片
        width, height = 120, 40
        image = Image.new('RGB', (width, height), (255, 255, 255))
        draw = ImageDraw.Draw(image)
        
        # 添加干扰线
        for _ in range(5):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = random.randint(0, width)
            y2 = random.randint(0, height)
            draw.line([(x1, y1), (x2, y2)], fill=(200, 200, 200), width=1)
        
        # 绘制验证码文字
        try:
            font = ImageFont.truetype("arial.ttf", 28)
        except:
            font = ImageFont.load_default()
        
        for i, char in enumerate(code):
            x = 10 + i * 25
            y = random.randint(2, 10)
            color = (random.randint(0, 100), random.randint(0, 100), random.randint(0, 100))
            draw.text((x, y), char, font=font, fill=color)
        
        # 添加噪点
        for _ in range(100):
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            draw.point((x, y), fill=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        
        # 转换为Base64
        import base64
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        # 保存到数据库
        record = CaptchaRecord(
            captcha_id=captcha_id,
            code=code,
            expires_at=expires_at
        )
        db.session.add(record)
        db.session.commit()
        
        return captcha_id, f"data:image/png;base64,{image_base64}", None
    
    @staticmethod
    def verify_captcha(captcha_id, user_code):
        """
        验证图形验证码
        
        Args:
            captcha_id: 验证码ID
            user_code: 用户输入的验证码
        
        Returns:
            (success, error): 是否成功和错误信息
        """
        if not captcha_id or not user_code:
            return False, "验证码不能为空"
        
        record = CaptchaRecord.query.filter_by(captcha_id=captcha_id).first()
        
        if not record:
            return False, "验证码不存在"
        
        if not record.is_valid():
            db.session.delete(record)
            db.session.commit()
            return False, "验证码已过期"
        
        if record.code.upper() != user_code.upper():
            return False, "验证码错误"
        
        # 标记为已使用
        record.used = True
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def send_email_code(email, purpose='register'):
        """
        发送邮箱验证码
        
        Args:
            email: 邮箱地址
            purpose: 用途 (register/login/reset)
        
        Returns:
            (success, error): 是否成功和错误信息
        """
        if not email or '@' not in email:
            return False, "邮箱格式不正确"
        
        # 检查是否频繁发送（1分钟内只能发一次）
        recent = EmailVerification.query.filter(
            EmailVerification.email == email,
            EmailVerification.purpose == purpose,
            EmailVerification.created_at > datetime.utcnow() - timedelta(minutes=1)
        ).first()
        
        if recent:
            return False, "发送太频繁，请稍后再试"
        
        # 生成验证码
        code = EmailVerification.generate_code()
        expires_at = datetime.utcnow() + timedelta(seconds=AuthService.EMAIL_CODE_TTL)
        
        # 保存到数据库
        verification = EmailVerification(
            email=email,
            code=code,
            purpose=purpose,
            expires_at=expires_at
        )
        db.session.add(verification)
        db.session.commit()
        
        # 发送邮件（这里需要配置邮件服务）
        success = AuthService._send_email(email, code, purpose)
        
        if not success:
            return False, "邮件发送失败，请稍后重试"
        
        return True, None
    
    @staticmethod
    def _send_email(email, code, purpose):
        """
        实际发送邮件的方法
        使用 yagmail 库发送邮件，兼容性更好
        """
        import os
        
        # 从环境变量获取邮件配置
        smtp_host = os.getenv('SMTP_HOST', '')
        smtp_port = int(os.getenv('SMTP_PORT', '465'))
        smtp_user = os.getenv('SMTP_USER', '')
        smtp_pass = os.getenv('SMTP_PASS', '')
        smtp_from = os.getenv('SMTP_FROM', smtp_user)
        
        if not smtp_host or not smtp_user or not smtp_pass:
            logger.warning(f"Email configuration missing, verification code: {code}")
            return False
        
        purpose_text = {
            'register': '注册账号',
            'login': '登录验证',
            'reset': '重置密码'
        }.get(purpose, '验证')
        
        subject = f"【AstrBot】{purpose_text}验证码"
        
        # HTML 邮件内容
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f5f5f5;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <h2 style="color: #333; border-bottom: 2px solid #F09199; padding-bottom: 10px;">AstrBot 验证码</h2>
                <p style="color: #666; font-size: 16px;">您好，</p>
                <p style="color: #666; font-size: 16px;">您正在进行<strong style="color: #F09199;">{purpose_text}</strong>操作，验证码为：</p>
                <div style="background: linear-gradient(135deg, #F09199 0%, #E8B4B8 100%); padding: 20px; border-radius: 8px; text-align: center; margin: 20px 0;">
                    <span style="font-size: 32px; font-weight: bold; letter-spacing: 8px; color: white; text-shadow: 2px 2px 4px rgba(0,0,0,0.2);">{code}</span>
                </div>
                <p style="color: #666; font-size: 14px;">验证码有效期为 <strong style="color: #F09199;">5分钟</strong>，请尽快使用。</p>
                <p style="color: #999; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
                    如果这不是您的操作，请忽略此邮件。<br>
                    此邮件由系统自动发送，请勿回复。
                </p>
            </div>
        </body>
        </html>
        """
        
        try:
            # 使用 yagmail 发送邮件
            import yagmail
            
            yag = yagmail.SMTP(
                user=smtp_user,
                password=smtp_pass,
                host=smtp_host,
                port=smtp_port
            )
            
            yag.send(
                to=email,
                subject=subject,
                contents=html_content
            )
            
            logger.info(f"Email sent successfully to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Email sending failed: {type(e).__name__}: {e}")
            return False
    
    @staticmethod
    def _attempt_key(email: str, purpose: str) -> str:
        return f"email_code_attempts:{purpose}:{email}"

    @staticmethod
    def _lockout_key(email: str, purpose: str) -> str:
        return f"email_code_lockout:{purpose}:{email}"

    @staticmethod
    def verify_email_code(email, code, purpose='register'):
        """
        验证邮箱验证码
        失败次数超过 EMAIL_CODE_MAX_ATTEMPTS 后锁定 EMAIL_CODE_LOCKOUT_TTL 秒，防暴力枚举。
        Redis 不可用时降级为"不限流但仍校验内容"。
        """
        if not email or not code:
            return False, "邮箱和验证码不能为空"

        lockout_key = AuthService._lockout_key(email, purpose)
        attempt_key = AuthService._attempt_key(email, purpose)

        # 检查是否处于锁定中
        try:
            if redis_client and redis_client.get(lockout_key):
                return False, "尝试次数过多，请稍后再试"
        except Exception:
            pass

        verification = EmailVerification.query.filter(
            EmailVerification.email == email,
            EmailVerification.purpose == purpose,
            EmailVerification.used == False
        ).order_by(EmailVerification.created_at.desc()).first()

        if not verification:
            return False, "验证码不存在"

        if not verification.is_valid():
            return False, "验证码已过期"

        if verification.code != code:
            # 累加失败次数
            try:
                if redis_client:
                    pipe = redis_client.pipeline()
                    pipe.incr(attempt_key)
                    pipe.expire(attempt_key, AuthService.EMAIL_CODE_TTL)
                    attempts, _ = pipe.execute()
                    attempts = int(attempts or 0)
                    if attempts >= AuthService.EMAIL_CODE_MAX_ATTEMPTS:
                        redis_client.setex(lockout_key, AuthService.EMAIL_CODE_LOCKOUT_TTL, "1")
                        redis_client.delete(attempt_key)
                        return False, "尝试次数过多，请稍后再试"
            except Exception as e:
                logger.warning(f"Redis attempt-counter failure: {e}")
            return False, "验证码错误"

        # 验证成功
        verification.used = True
        db.session.commit()

        try:
            if redis_client:
                redis_client.delete(attempt_key)
                redis_client.delete(lockout_key)
        except Exception:
            pass

        return True, None

    @staticmethod
    def reset_password(email: str, email_code: str, new_password: str):
        """
        重置密码：验证邮箱+验证码后写入新密码哈希。
        """
        if not email or not email_code or not new_password:
            return False, "缺少必要参数"
        if len(new_password) < 6:
            return False, "密码至少需要6个字符"

        success, error = AuthService.verify_email_code(email, email_code, 'reset')
        if not success:
            return False, error

        user = User.query.filter_by(email=email).first()
        if not user:
            return False, "该邮箱未注册"
        if not user.is_active:
            return False, "账号已被禁用"

        user.set_password(new_password)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            logger.error(f"Password reset failed for user {user.id}: {e}", exc_info=True)
            return False, "系统错误，请稍后重试"

        # 重置后吊销该用户已有的所有会话（通过维护用户级版本号实现）
        try:
            if redis_client:
                redis_client.incr(f"user_session_version:{user.id}")
        except Exception:
            pass

        logger.info(f"Password reset for user {user.id}")
        return True, None
    
    @staticmethod
    def register_user(email, password, username, email_code, captcha_id=None, captcha_code=None):
        """
        注册新用户
        
        Args:
            email: 邮箱地址
            password: 密码
            username: 用户名（必填）
            email_code: 邮箱验证码
            captcha_id: 图形验证码ID（可选）
            captcha_code: 图形验证码（可选）
        
        Returns:
            (user, error): 用户对象和错误信息
        """
        # 验证图形验证码（如果提供）
        if captcha_id and captcha_code:
            success, error = AuthService.verify_captcha(captcha_id, captcha_code)
            if not success:
                return None, error
        
        # 验证邮箱格式
        if not email or '@' not in email:
            return None, "邮箱格式不正确"
        
        # 验证用户名（必填）
        if not username or len(username.strip()) < 2:
            return None, "用户名至少需要2个字符"
        
        if len(username) > 20:
            return None, "用户名不能超过20个字符"
        
        # 验证密码强度
        if not password or len(password) < 6:
            return None, "密码至少需要6个字符"
        
        # 验证邮箱验证码
        if not email_code:
            return None, "请输入邮箱验证码"
        
        success, error = AuthService.verify_email_code(email, email_code, 'register')
        if not success:
            return None, error
        
        # 检查邮箱是否已存在
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return None, "该邮箱已被注册"
        
        # 生成唯一UID
        uid = User.generate_uid()
        
        # 创建新用户
        user = User(
            uid=uid,
            email=email,
            username=username.strip(),
            is_verified=True  # 邮箱已验证
        )
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            logger.info(f"New user registered: {email}")
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, f"注册失败: {str(e)}"
    
    @staticmethod
    def login_user(email, password, captcha_id=None, captcha_code=None):
        """
        用户登录（密码方式）
        
        Args:
            email: 邮箱地址
            password: 密码
            captcha_id: 图形验证码ID（可选）
            captcha_code: 图形验证码（可选）
        
        Returns:
            (user, token, error): 用户对象、会话令牌和错误信息
        """
        # 验证图形验证码（如果提供）
        if captcha_id and captcha_code:
            success, error = AuthService.verify_captcha(captcha_id, captcha_code)
            if not success:
                return None, None, error
        
        # 查找用户
        user = User.query.filter_by(email=email).first()
        
        if not user:
            logger.warning(f"Login failed: user not found for email={email}")
            return None, None, "邮箱或密码错误"
        
        # 验证密码
        if not user.check_password(password):
            logger.warning(f"Login failed: wrong password for email={email}, user_id={user.id}")
            return None, None, "邮箱或密码错误"
        
        # 检查用户状态
        if not user.is_active:
            return None, None, "账号已被禁用"
        
        # 生成会话令牌
        token = secrets.token_urlsafe(32)
        
        # 存储会话数据
        session_data = {
            'user_id': user.id,
            'email': user.email,
            'username': user.username,
            'created_at': datetime.utcnow().isoformat()
        }
        
        # 持久化会话：优先 Redis，不可用时降级为 JWT
        try:
            redis_key = CacheKeys.user_session(token)
            redis_client.setex(
                redis_key,
                AuthService.SESSION_TTL,
                json.dumps(session_data)
            )
        except Exception as e:
            logger.warning(f"Redis unavailable, falling back to JWT for user {user.id}: {e}")
            token = create_access_token(
                identity=str(user.id),
                additional_claims={
                    'user_id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'is_admin': user.is_admin,
                }
            )

        # 更新最后登录时间
        user.update_last_login()

        return user, token, None

    @staticmethod
    def login_with_email_code(email, email_code, captcha_id=None, captcha_code=None):
        """
        用户登录（邮箱验证码方式）
        
        Args:
            email: 邮箱地址
            email_code: 邮箱验证码
            captcha_id: 图形验证码ID（可选）
            captcha_code: 图形验证码（可选）
        
        Returns:
            (user, token, error): 用户对象、会话令牌和错误信息
        """
        # 验证图形验证码（如果提供）
        if captcha_id and captcha_code:
            success, error = AuthService.verify_captcha(captcha_id, captcha_code)
            if not success:
                return None, None, error
        
        # 验证邮箱验证码
        if not email_code:
            return None, None, "请输入邮箱验证码"
        
        success, error = AuthService.verify_email_code(email, email_code, 'login')
        if not success:
            return None, None, error
        
        # 查找用户
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return None, None, "该邮箱未注册"
        
        # 检查用户状态
        if not user.is_active:
            return None, None, "账号已被禁用"
        
        # 生成会话令牌
        token = secrets.token_urlsafe(32)
        
        # 存储会话数据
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
            logger.warning(f"Redis unavailable, falling back to JWT for user {user.id}: {e}")
            token = create_access_token(
                identity=str(user.id),
                additional_claims={
                    'user_id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'is_admin': user.is_admin,
                }
            )

        # 更新最后登录时间
        user.update_last_login()

        return user, token, None

    @staticmethod
    def verify_token(token):
        """
        验证会话令牌
        """
        if not token:
            return None

        # 先检查 Token 黑名单（logout 后即使 TTL 内仍要拒绝）
        try:
            if redis_client and redis_client.get(f"{AuthService.TOKEN_BLACKLIST_PREFIX}{token}"):
                return None
        except Exception:
            pass

        session_data = None
        redis_ok = False
        try:
            redis_key = CacheKeys.user_session(token)
            session_json = redis_client.get(redis_key)
            if session_json:
                session_data = json.loads(session_json)
            redis_ok = True
        except Exception:
            pass

        if session_data:
            # 检查用户级会话版本
            try:
                current_version = redis_client.get(f"user_session_version:{session_data['user_id']}")
                session_version = session_data.get('session_version', '0')
                if current_version and str(current_version) != str(session_version):
                    redis_client.delete(redis_key)
                    return None
            except Exception:
                pass

            user = User.query.get(session_data['user_id'])
            if not user or not user.is_active:
                try:
                    redis_client.delete(CacheKeys.user_session(token))
                except Exception:
                    pass
                return None
            return user

        # Redis 不可用或找不到 session，尝试 JWT 验证
        try:
            from flask_jwt_extended import decode_token
            decoded = decode_token(token)
            user_id = decoded.get('user_id') or decoded.get('sub')
            if user_id:
                user = User.query.get(int(user_id))
                if user and user.is_active:
                    return user
        except Exception as e:
            logger.debug(f"JWT decode failed: {e}")

        return None

    @staticmethod
    def logout_user(token):
        """
        用户登出：删除 session + 加入 token 黑名单直到原 TTL 到期
        """
        if not token:
            return

        try:
            redis_key = CacheKeys.user_session(token)
            ttl = redis_client.ttl(redis_key)
            redis_client.delete(redis_key)
            # 黑名单 TTL 至少等于原 session TTL，避免提早过期
            blacklist_ttl = ttl if ttl and ttl > 0 else AuthService.SESSION_TTL
            redis_client.setex(
                f"{AuthService.TOKEN_BLACKLIST_PREFIX}{token}",
                blacklist_ttl,
                "1"
            )
        except Exception as e:
            logger.error(f"Logout token blacklist failed: {e}")
    
    @staticmethod
    def get_user_by_id(user_id):
        """
        根据 ID 获取用户
        
        Args:
            user_id: 用户 ID
        
        Returns:
            user: 用户对象
        """
        return User.query.get(user_id)
    
    @staticmethod
    def get_user_by_email(email):
        """
        根据邮箱获取用户
        
        Args:
            email: 邮箱地址
        
        Returns:
            user: 用户对象
        """
        return User.query.filter_by(email=email).first()
