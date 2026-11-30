import os
from pathlib import Path
from datetime import timedelta

class Config:
    # Database configuration
    # 默认使用 SQLite，存储在 instance 目录
    _base_dir = Path(__file__).parent.parent.resolve()
    _default_db = f"sqlite:///{_base_dir / 'instance' / 'data.db'}"
    
    # 处理环境变量中的相对路径
    _env_db = os.getenv("DATABASE_URL", "")
    if _env_db.startswith("sqlite:///instance/"):
        # 转换相对路径为绝对路径
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{_base_dir / 'instance' / 'data.db'}"
    elif _env_db:
        SQLALCHEMY_DATABASE_URI = _env_db
    else:
        SQLALCHEMY_DATABASE_URI = _default_db
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 数据库连接池与隔离级别（仅 PG/MySQL 生效；SQLite 自动忽略）
    _is_sqlite = SQLALCHEMY_DATABASE_URI.startswith("sqlite:")
    if _is_sqlite:
        SQLALCHEMY_ENGINE_OPTIONS = {
            "pool_pre_ping": True,
        }
    else:
        SQLALCHEMY_ENGINE_OPTIONS = {
            "pool_size": int(os.getenv("DB_POOL_SIZE", "10")),
            "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "5")),
            "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", "3600")),
            "pool_pre_ping": True,
            "isolation_level": os.getenv("DB_ISOLATION_LEVEL", "READ COMMITTED"),
        }
    
    # Redis configuration - 优化版（2026-03-19 技术审查）
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_CACHE_TTL = int(os.getenv("REDIS_CACHE_TTL", "86400"))  # 24 hours in seconds
    
    # 连接池优化：从 10 提升至 50，支持高并发
    REDIS_MAX_CONNECTIONS = int(os.getenv("REDIS_MAX_CONNECTIONS", "50"))
    REDIS_SOCKET_TIMEOUT = int(os.getenv("REDIS_SOCKET_TIMEOUT", "3"))  # 降低超时
    REDIS_SOCKET_CONNECT_TIMEOUT = int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT", "3"))
    
    # 连接池健康检查
    REDIS_HEALTH_CHECK_INTERVAL = int(os.getenv("REDIS_HEALTH_CHECK_INTERVAL", "30"))
    REDIS_RETRY_ON_TIMEOUT = True
    
    # Email configuration (SMTP)
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASS = os.getenv("SMTP_PASS", "")
    SMTP_FROM = os.getenv("SMTP_FROM", "")
    
    # Conversation management configuration
    CONVERSATION_CONTEXT_WINDOW = int(os.getenv("CONVERSATION_CONTEXT_WINDOW", "10"))
    # Maximum number of messages to include in LLM context
    
    CONVERSATION_MAX_HISTORY = int(os.getenv("CONVERSATION_MAX_HISTORY", "10"))
    # Maximum number of conversations to return in history list
    
    CONVERSATION_MAX_MESSAGE_LENGTH = int(os.getenv("CONVERSATION_MAX_MESSAGE_LENGTH", "4000"))
    # Maximum length of a single message in characters
    
    # Celery configuration
    CELERY_BROKER_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # WeChat configuration
    WE_COM_CORP_ID = os.getenv("WE_COM_CORP_ID", "")
    WE_COM_CORP_SECRET = os.getenv("WE_COM_CORP_SECRET", "")
    WE_COM_AGENT_ID = os.getenv("WE_COM_AGENT_ID", "")
    WECOM_CALLBACK_TOKEN = os.getenv("WECOM_CALLBACK_TOKEN", "")
    WECOM_ENCODING_AES_KEY = os.getenv("WECOM_ENCODING_AES_KEY", "")
    
    # CORS configuration
    # 允许的前端域名列表，用逗号分隔
    # 开发环境默认值
    _default_origins = "http://localhost:3000,http://localhost:5173,http://localhost:8080"
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", _default_origins).split(",")
    
    # DeepSeek AI configuration
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

    # 虎皮椒 (Xunhupay) 支付配置 — 所有敏感凭证必须通过环境变量提供
    # 微信 / 支付宝走的是同一个网关但使用不同的 appid+key，按 payment_type 在路由里选择
    XUNHU_PAY_GATEWAY = os.getenv("XUNHU_PAY_GATEWAY", "https://api.xunhupay.com/payment/do.html")
    XUNHU_PAY_NOTIFY_URL = os.getenv("XUNHU_PAY_NOTIFY_URL", "")
    XUNHU_PAY_RETURN_URL = os.getenv("XUNHU_PAY_RETURN_URL", "")

    # 微信通道
    XUNHU_PAY_WECHAT_APPID = os.getenv("XUNHU_PAY_WECHAT_APPID", "")
    XUNHU_PAY_WECHAT_KEY = os.getenv("XUNHU_PAY_WECHAT_KEY", "")
    XUNHU_PAY_WECHAT_MCH_ID = os.getenv("XUNHU_PAY_WECHAT_MCH_ID", "")

    # 支付宝通道
    XUNHU_PAY_ALIPAY_APPID = os.getenv("XUNHU_PAY_ALIPAY_APPID", "")
    XUNHU_PAY_ALIPAY_KEY = os.getenv("XUNHU_PAY_ALIPAY_KEY", "")
    XUNHU_PAY_ALIPAY_MCH_ID = os.getenv("XUNHU_PAY_ALIPAY_MCH_ID", "")

    # 兼容旧变量名（默认微信通道）
    XUNHU_PAY_APPID = os.getenv("XUNHU_PAY_APPID", "") or XUNHU_PAY_WECHAT_APPID
    XUNHU_PAY_KEY = os.getenv("XUNHU_PAY_KEY", "") or XUNHU_PAY_WECHAT_KEY

    # Flask configuration
    # ⚠️  生产环境必须通过环境变量设置 SECRET_KEY，否则 JWT 将使用不安全的默认密钥
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    IS_PRODUCTION = os.getenv("FLASK_ENV", "development").lower() == "production"

    # Cookie 安全：生产环境强制要求 HTTPS
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "true" if IS_PRODUCTION else "false").lower() == "true"
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")

    # 启动校验：生产环境拒绝使用默认/空密钥
    if IS_PRODUCTION:
        if not SECRET_KEY or SECRET_KEY == "dev-secret-key-change-in-production":
            raise RuntimeError("生产环境必须通过环境变量设置安全的 SECRET_KEY")
        if not DEEPSEEK_API_KEY:
            import logging as _logging
            _logging.getLogger(__name__).warning("DEEPSEEK_API_KEY 未配置，相关 AI 功能将不可用")
        if not (XUNHU_PAY_WECHAT_KEY or XUNHU_PAY_ALIPAY_KEY):
            import logging as _logging
            _logging.getLogger(__name__).warning("虎皮椒 微信/支付宝 密钥均未配置，支付功能将不可用")
    
    # JWT configuration for admin system
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "900")))  # 15 minutes
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", "604800")))  # 7 days
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"
