"""
Monitoring and Metrics Utilities
监控和指标工具

提供应用性能监控、错误追踪和关键指标收集功能
"""

import time
import functools
from datetime import datetime
from typing import Callable, Any, Dict
from flask import request, g
import logging

logger = logging.getLogger(__name__)


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.metrics = {
            'api_calls': {},
            'db_queries': {},
            'cache_hits': 0,
            'cache_misses': 0,
            'errors': []
        }
    
    def record_api_call(self, endpoint: str, duration: float, status_code: int):
        """记录API调用"""
        if endpoint not in self.metrics['api_calls']:
            self.metrics['api_calls'][endpoint] = {
                'count': 0,
                'total_duration': 0,
                'avg_duration': 0,
                'min_duration': float('inf'),
                'max_duration': 0,
                'status_codes': {}
            }
        
        metric = self.metrics['api_calls'][endpoint]
        metric['count'] += 1
        metric['total_duration'] += duration
        metric['avg_duration'] = metric['total_duration'] / metric['count']
        metric['min_duration'] = min(metric['min_duration'], duration)
        metric['max_duration'] = max(metric['max_duration'], duration)
        
        # 记录状态码
        status_key = str(status_code)
        metric['status_codes'][status_key] = metric['status_codes'].get(status_key, 0) + 1
    
    def record_db_query(self, query_type: str, duration: float):
        """记录数据库查询"""
        if query_type not in self.metrics['db_queries']:
            self.metrics['db_queries'][query_type] = {
                'count': 0,
                'total_duration': 0,
                'avg_duration': 0
            }
        
        metric = self.metrics['db_queries'][query_type]
        metric['count'] += 1
        metric['total_duration'] += duration
        metric['avg_duration'] = metric['total_duration'] / metric['count']
    
    def record_cache_hit(self):
        """记录缓存命中"""
        self.metrics['cache_hits'] += 1
    
    def record_cache_miss(self):
        """记录缓存未命中"""
        self.metrics['cache_misses'] += 1
    
    def record_error(self, error_type: str, error_message: str, endpoint: str = None):
        """记录错误"""
        self.metrics['errors'].append({
            'type': error_type,
            'message': error_message,
            'endpoint': endpoint,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        # 只保留最近100个错误
        if len(self.metrics['errors']) > 100:
            self.metrics['errors'] = self.metrics['errors'][-100:]
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取所有指标"""
        cache_total = self.metrics['cache_hits'] + self.metrics['cache_misses']
        cache_hit_rate = (self.metrics['cache_hits'] / cache_total * 100) if cache_total > 0 else 0
        
        return {
            'api_calls': self.metrics['api_calls'],
            'db_queries': self.metrics['db_queries'],
            'cache': {
                'hits': self.metrics['cache_hits'],
                'misses': self.metrics['cache_misses'],
                'hit_rate': f"{cache_hit_rate:.2f}%"
            },
            'errors': self.metrics['errors'][-10:]  # 只返回最近10个错误
        }
    
    def reset_metrics(self):
        """重置所有指标"""
        self.metrics = {
            'api_calls': {},
            'db_queries': {},
            'cache_hits': 0,
            'cache_misses': 0,
            'errors': []
        }


# 全局监控器实例
monitor = PerformanceMonitor()


def track_performance(func: Callable) -> Callable:
    """
    性能追踪装饰器
    自动记录函数执行时间
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            
            # 记录成功的调用
            logger.debug(f"{func.__name__} executed in {duration:.4f}s")
            
            return result
        except Exception as e:
            duration = time.time() - start_time
            
            # 记录失败的调用
            logger.error(f"{func.__name__} failed after {duration:.4f}s: {str(e)}")
            monitor.record_error(
                error_type=type(e).__name__,
                error_message=str(e),
                endpoint=func.__name__
            )
            
            raise
    
    return wrapper


def track_api_call(func: Callable) -> Callable:
    """
    API调用追踪装饰器
    记录API端点的性能指标
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        endpoint = request.endpoint or 'unknown'
        
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            
            # 获取响应状态码
            status_code = 200
            if hasattr(result, 'status_code'):
                status_code = result.status_code
            elif isinstance(result, tuple) and len(result) > 1:
                status_code = result[1]
            
            # 记录API调用
            monitor.record_api_call(endpoint, duration, status_code)
            
            # 记录慢查询
            if duration > 1.0:  # 超过1秒
                logger.warning(f"Slow API call: {endpoint} took {duration:.4f}s")
            
            return result
        except Exception as e:
            duration = time.time() - start_time
            monitor.record_api_call(endpoint, duration, 500)
            monitor.record_error(
                error_type=type(e).__name__,
                error_message=str(e),
                endpoint=endpoint
            )
            raise
    
    return wrapper


class MetricsCollector:
    """指标收集器"""
    
    @staticmethod
    def collect_frontend_integration_metrics():
        """收集前端集成功能的关键指标"""
        from app.models.ink_coin import InkCoin, InkCoinTransaction
        from app.models.fortune_record import FortuneRecord
        from app.models.mbti_result import MBTIResult
        from app.extensions import db
        
        metrics = {}
        
        try:
            # 墨币系统指标
            metrics['ink_coins'] = {
                'total_accounts': InkCoin.query.count(),
                'total_balance': db.session.query(db.func.sum(InkCoin.balance)).scalar() or 0,
                'total_earned': db.session.query(db.func.sum(InkCoin.total_earned)).scalar() or 0,
                'total_spent': db.session.query(db.func.sum(InkCoin.total_spent)).scalar() or 0,
                'total_transactions': InkCoinTransaction.query.count()
            }
            
            # 抽签系统指标
            from datetime import date
            today = date.today()
            metrics['fortune'] = {
                'total_records': FortuneRecord.query.count(),
                'today_draws': FortuneRecord.query.filter_by(fortune_date=today).count(),
                'fortune_distribution': {}
            }
            
            # 统计运势分布
            fortune_keys = ['super_luck', 'good_luck', 'small_luck', 'calm_luck', 'bad_luck']
            for key in fortune_keys:
                count = FortuneRecord.query.filter_by(fortune_key=key).count()
                metrics['fortune']['fortune_distribution'][key] = count
            
            # MBTI系统指标
            metrics['mbti'] = {
                'total_results': MBTIResult.query.count(),
                'personality_distribution': {}
            }
            
            # 统计性格类型分布
            personality_types = ['INTJ', 'INTP', 'ENTJ', 'ENTP', 'INFJ', 'INFP', 'ENFJ', 'ENFP',
                               'ISTJ', 'ISFJ', 'ESTJ', 'ESFJ', 'ISTP', 'ISFP', 'ESTP', 'ESFP']
            for ptype in personality_types:
                count = MBTIResult.query.filter_by(personality_type=ptype).count()
                if count > 0:
                    metrics['mbti']['personality_distribution'][ptype] = count
            
            return metrics
        except Exception as e:
            logger.error(f"Failed to collect metrics: {str(e)}")
            return {'error': str(e)}


def log_request_info():
    """记录请求信息（在请求开始时调用）"""
    g.start_time = time.time()
    
    logger.info(
        f"Request started: {request.method} {request.path}",
        extra={
            'method': request.method,
            'path': request.path,
            'remote_addr': request.remote_addr,
            'user_agent': request.user_agent.string
        }
    )


def log_response_info(response):
    """记录响应信息（在请求结束时调用）"""
    if hasattr(g, 'start_time'):
        duration = time.time() - g.start_time
        
        logger.info(
            f"Request completed: {request.method} {request.path} - {response.status_code} ({duration:.4f}s)",
            extra={
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'duration': duration
            }
        )
    
    return response


def setup_monitoring(app):
    """
    设置监控
    在Flask应用中注册监控钩子
    """
    @app.before_request
    def before_request():
        log_request_info()
    
    @app.after_request
    def after_request(response):
        return log_response_info(response)
    
    @app.route('/api/metrics', methods=['GET'])
    def get_metrics():
        """获取应用指标（需要管理员权限）"""
        from app.utils.response import make_success_response
        from app.utils.decorators import require_admin

        # 通过装饰器内联调用，保证权限校验
        @require_admin
        def _inner(user):
            performance_metrics = monitor.get_metrics()
            business_metrics = MetricsCollector.collect_frontend_integration_metrics()

            return make_success_response(data={
                'performance': performance_metrics,
                'business': business_metrics,
                'timestamp': datetime.utcnow().isoformat()
            })

        return _inner()
    
    logger.info("Monitoring setup completed")
