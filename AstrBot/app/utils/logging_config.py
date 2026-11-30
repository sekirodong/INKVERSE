"""
Logging Configuration
日志配置模块

提供统一的日志配置和管理
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器（用于控制台输出）"""
    
    # ANSI颜色代码
    COLORS = {
        'DEBUG': '\033[36m',      # 青色
        'INFO': '\033[32m',       # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',      # 红色
        'CRITICAL': '\033[35m',   # 紫色
    }
    RESET = '\033[0m'
    
    def format(self, record):
        # 添加颜色
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        
        return super().format(record)


def setup_logging(app):
    """
    设置应用日志
    
    Args:
        app: Flask应用实例
    """
    # 获取配置
    log_level = app.config.get('LOG_LEVEL', 'INFO')
    log_file = app.config.get('LOG_FILE', 'logs/astrbot.log')
    log_max_size = app.config.get('LOG_MAX_SIZE', 10) * 1024 * 1024  # MB转字节
    log_backup_count = app.config.get('LOG_BACKUP_COUNT', 5)
    log_to_console = app.config.get('LOG_TO_CONSOLE', True)
    
    # 创建日志目录
    log_dir = Path(log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # 设置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 1. 文件处理器（带轮转）
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=log_max_size,
        backupCount=log_backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, log_level.upper()))
    
    # 文件日志格式
    file_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)
    
    # 2. 控制台处理器（可选）
    if log_to_console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, log_level.upper()))
        
        # 控制台使用彩色格式
        console_formatter = ColoredFormatter(
            '[%(asctime)s] %(levelname)s: %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    # 3. 错误日志单独文件
    error_log_file = log_file.replace('.log', '_error.log')
    error_handler = logging.handlers.RotatingFileHandler(
        error_log_file,
        maxBytes=log_max_size,
        backupCount=log_backup_count,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    root_logger.addHandler(error_handler)
    
    # 4. 前端集成功能专用日志
    frontend_log_file = str(log_dir / 'frontend_integration.log')
    frontend_handler = logging.handlers.RotatingFileHandler(
        frontend_log_file,
        maxBytes=log_max_size,
        backupCount=log_backup_count,
        encoding='utf-8'
    )
    frontend_handler.setLevel(logging.INFO)
    
    # 详细格式，包含更多上下文信息
    detailed_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s [%(name)s.%(funcName)s:%(lineno)d] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    frontend_handler.setFormatter(detailed_formatter)
    
    # 只记录前端集成相关的日志
    frontend_logger = logging.getLogger('app.routes.metaphysics')
    frontend_logger.addHandler(frontend_handler)
    frontend_logger.setLevel(logging.INFO)
    
    # 设置第三方库的日志级别
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy').setLevel(logging.WARNING)
    
    app.logger.info(f"Logging configured: level={log_level}, file={log_file}")


class RequestLogger:
    """请求日志记录器"""
    
    @staticmethod
    def log_api_request(endpoint: str, method: str, user_id: int = None, params: dict = None):
        """记录API请求"""
        logger = logging.getLogger('app.api')
        
        log_data = {
            'endpoint': endpoint,
            'method': method,
            'user_id': user_id,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if params:
            log_data['params'] = params
        
        logger.info(f"API Request: {method} {endpoint}", extra=log_data)
    
    @staticmethod
    def log_api_response(endpoint: str, status_code: int, duration: float, error: str = None):
        """记录API响应"""
        logger = logging.getLogger('app.api')
        
        log_data = {
            'endpoint': endpoint,
            'status_code': status_code,
            'duration': f"{duration:.4f}s",
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if error:
            log_data['error'] = error
            logger.error(f"API Response: {endpoint} - {status_code} ({duration:.4f}s) - Error: {error}", extra=log_data)
        else:
            logger.info(f"API Response: {endpoint} - {status_code} ({duration:.4f}s)", extra=log_data)


class BusinessLogger:
    """业务日志记录器"""
    
    @staticmethod
    def log_fortune_draw(user_id: int, fortune_key: str, coins: int):
        """记录抽签事件"""
        logger = logging.getLogger('app.business.fortune')
        logger.info(
            f"User {user_id} drew fortune: {fortune_key} (coins: {coins})",
            extra={
                'user_id': user_id,
                'fortune_key': fortune_key,
                'coins': coins,
                'event': 'fortune_draw',
                'timestamp': datetime.utcnow().isoformat()
            }
        )
    
    @staticmethod
    def log_ink_coin_transaction(user_id: int, amount: int, transaction_type: str, reason: str):
        """记录墨币交易"""
        logger = logging.getLogger('app.business.ink_coin')
        logger.info(
            f"User {user_id} {transaction_type} {abs(amount)} coins: {reason}",
            extra={
                'user_id': user_id,
                'amount': amount,
                'type': transaction_type,
                'reason': reason,
                'event': 'ink_coin_transaction',
                'timestamp': datetime.utcnow().isoformat()
            }
        )
    
    @staticmethod
    def log_mbti_test(user_id: int, personality_type: str):
        """记录MBTI测试"""
        logger = logging.getLogger('app.business.mbti')
        logger.info(
            f"User {user_id} completed MBTI test: {personality_type}",
            extra={
                'user_id': user_id,
                'personality_type': personality_type,
                'event': 'mbti_test_completed',
                'timestamp': datetime.utcnow().isoformat()
            }
        )


class SecurityLogger:
    """安全日志记录器"""
    
    @staticmethod
    def log_auth_attempt(username: str, success: bool, ip_address: str):
        """记录认证尝试"""
        logger = logging.getLogger('app.security.auth')
        
        if success:
            logger.info(
                f"Successful login: {username} from {ip_address}",
                extra={
                    'username': username,
                    'ip_address': ip_address,
                    'event': 'login_success',
                    'timestamp': datetime.utcnow().isoformat()
                }
            )
        else:
            logger.warning(
                f"Failed login attempt: {username} from {ip_address}",
                extra={
                    'username': username,
                    'ip_address': ip_address,
                    'event': 'login_failed',
                    'timestamp': datetime.utcnow().isoformat()
                }
            )
    
    @staticmethod
    def log_suspicious_activity(user_id: int, activity: str, details: dict = None):
        """记录可疑活动"""
        logger = logging.getLogger('app.security.suspicious')
        
        log_data = {
            'user_id': user_id,
            'activity': activity,
            'event': 'suspicious_activity',
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if details:
            log_data.update(details)
        
        logger.warning(f"Suspicious activity detected: {activity} by user {user_id}", extra=log_data)


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的日志记录器
    
    Args:
        name: 日志记录器名称
    
    Returns:
        logging.Logger实例
    """
    return logging.getLogger(name)
