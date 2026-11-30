"""
AI Retry Utility - AI 调用重试装饰器
实施指数退避重试机制，提升 AI 调用健壮性
根据技术审查报告实现（2026-03-19）
"""
import time
import logging
from functools import wraps
from typing import Callable, Type, Tuple
import requests

logger = logging.getLogger(__name__)


def retry_with_exponential_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (requests.exceptions.RequestException,)
):
    """
    指数退避重试装饰器
    
    Args:
        max_retries: 最大重试次数（默认 3 次）
        base_delay: 基础延迟秒数（默认 1 秒）
        max_delay: 最大延迟秒数（默认 60 秒）
        exponential_base: 指数基数（默认 2）
        exceptions: 需要重试的异常类型元组
    
    Returns:
        装饰器函数
    
    Example:
        @retry_with_exponential_backoff(max_retries=3, base_delay=2.0)
        def call_ai_api():
            response = requests.post(url, json=data)
            return response.json()
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            
            while retries <= max_retries:
                try:
                    return func(*args, **kwargs)
                    
                except exceptions as e:
                    retries += 1
                    
                    # 达到最大重试次数，抛出异常
                    if retries > max_retries:
                        logger.error(
                            f"Max retries ({max_retries}) exceeded for {func.__name__}. "
                            f"Last error: {str(e)}"
                        )
                        raise
                    
                    # 计算延迟时间（指数退避）
                    delay = min(
                        base_delay * (exponential_base ** (retries - 1)),
                        max_delay
                    )
                    
                    # 特殊处理 429 (Rate Limit) - 使用服务器建议的重试时间
                    if isinstance(e, requests.exceptions.HTTPError):
                        if hasattr(e, 'response') and e.response is not None:
                            if e.response.status_code == 429:
                                retry_after = e.response.headers.get('Retry-After')
                                if retry_after:
                                    try:
                                        delay = float(retry_after)
                                    except ValueError:
                                        pass
                    
                    logger.warning(
                        f"Retry {retries}/{max_retries} for {func.__name__} "
                        f"after {delay:.2f}s due to: {type(e).__name__}: {str(e)}"
                    )
                    
                    time.sleep(delay)
            
            return None
        
        return wrapper
    return decorator


def retry_on_timeout(max_retries: int = 2, base_delay: float = 2.0):
    """
    超时重试装饰器（简化版）
    
    Args:
        max_retries: 最大重试次数
        base_delay: 基础延迟秒数
    
    Returns:
        装饰器函数
    """
    return retry_with_exponential_backoff(
        max_retries=max_retries,
        base_delay=base_delay,
        exceptions=(requests.exceptions.Timeout, requests.exceptions.ConnectionError)
    )
