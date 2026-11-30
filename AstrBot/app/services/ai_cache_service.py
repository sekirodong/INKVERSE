"""
AI Cache Service - AI 响应缓存服务
实施多层缓存策略，降低 API 调用成本，提升响应速度
根据技术审查报告实现（2026-03-19）

预期效果：
- 缓存命中率：30-50%
- 响应时间：10s → 50ms（降低 99.5%）
- API 调用成本降低 30-50%
"""
import hashlib
import json
import logging
from typing import Optional
from app.extensions import redis_client

logger = logging.getLogger(__name__)


class AICacheService:
    """AI 响应缓存服务"""
    
    CACHE_PREFIX = "ai:response:"
    DEFAULT_TTL = 3600 * 24 * 7  # 7 天
    
    @staticmethod
    def _generate_cache_key(prompt: str, model: str, temperature: float) -> str:
        """
        生成缓存键
        
        Args:
            prompt: 用户提示词
            model: 模型名称
            temperature: 生成温度
        
        Returns:
            缓存键
        """
        content = f"{model}:{temperature}:{prompt}"
        hash_key = hashlib.md5(content.encode()).hexdigest()
        return f"{AICacheService.CACHE_PREFIX}{hash_key}"
    
    @staticmethod
    def get_cached_response(prompt: str, model: str, temperature: float) -> Optional[str]:
        """
        获取缓存的 AI 响应
        
        Args:
            prompt: 用户提示词
            model: 模型名称
            temperature: 生成温度
        
        Returns:
            缓存的响应文本，未命中返回 None
        """
        if not redis_client:
            logger.warning("Redis not available, cache disabled")
            return None
        
        try:
            key = AICacheService._generate_cache_key(prompt, model, temperature)
            cached = redis_client.get(key)
            
            if cached:
                logger.info(f"AI cache hit for prompt: {prompt[:50]}...")
                return cached
            else:
                logger.debug(f"AI cache miss for prompt: {prompt[:50]}...")
                return None
        except Exception as e:
            logger.error(f"Error getting cached AI response: {e}")
            return None
    
    @staticmethod
    def cache_response(prompt: str, model: str, temperature: float, 
                      response: str, ttl: int = DEFAULT_TTL):
        """
        缓存 AI 响应
        
        Args:
            prompt: 用户提示词
            model: 模型名称
            temperature: 生成温度
            response: AI 响应文本
            ttl: 缓存过期时间（秒）
        """
        if not redis_client:
            return
        
        try:
            key = AICacheService._generate_cache_key(prompt, model, temperature)
            redis_client.setex(key, ttl, response)
            logger.debug(f"Cached AI response for prompt: {prompt[:50]}...")
        except Exception as e:
            logger.error(f"Error caching AI response: {e}")
    
    @staticmethod
    def invalidate_cache(prompt: str, model: str, temperature: float):
        """
        使缓存失效
        
        Args:
            prompt: 用户提示词
            model: 模型名称
            temperature: 生成温度
        """
        if not redis_client:
            return
        
        try:
            key = AICacheService._generate_cache_key(prompt, model, temperature)
            redis_client.delete(key)
            logger.info(f"Invalidated AI cache for prompt: {prompt[:50]}...")
        except Exception as e:
            logger.error(f"Error invalidating AI cache: {e}")
    
    @staticmethod
    def get_cache_stats() -> dict:
        """
        获取缓存统计信息
        
        Returns:
            缓存统计字典
        """
        if not redis_client:
            return {"enabled": False}
        
        try:
            # 获取所有 AI 缓存键
            pattern = f"{AICacheService.CACHE_PREFIX}*"
            keys = redis_client.keys(pattern)
            
            return {
                "enabled": True,
                "total_cached_responses": len(keys),
                "cache_prefix": AICacheService.CACHE_PREFIX,
                "default_ttl_days": AICacheService.DEFAULT_TTL / 86400
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {"enabled": True, "error": str(e)}
