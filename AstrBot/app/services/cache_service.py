"""
Cache Service - Redis cache layer for conversation management
Implements caching operations with TTL management and fallback handling.
Requirements: 3.1, 3.2, 3.3, 9.4
"""
import json
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.extensions import redis_client
from app.config import Config
from app.utils.cache_keys import CacheKeys

logger = logging.getLogger(__name__)


class CacheService:
    """Service for managing Redis cache operations."""
    
    def __init__(self, redis_client=None, ttl: int = None):
        """
        Initialize cache service.
        
        Args:
            redis_client: Redis client instance (uses global if None)
            ttl: Time-to-live in seconds (uses config default if None)
        """
        from app.extensions import redis_client as global_redis
        self.redis = redis_client if redis_client is not None else global_redis
        self.ttl = ttl if ttl is not None else Config.REDIS_CACHE_TTL
    
    def _is_available(self) -> bool:
        """Check if Redis is available."""
        if self.redis is None:
            return False
        try:
            self.redis.ping()
            return True
        except Exception as e:
            logger.warning(f"Redis unavailable: {e}")
            return False
    
    # Active conversation caching
    
    def get_active_conversation_id(self, user_identifier: str) -> Optional[int]:
        """
        Get the active conversation ID for a user from cache.
        
        Args:
            user_identifier: User identifier (e.g., "wecom:user_id")
            
        Returns:
            Conversation ID or None if not cached
        """
        if not self._is_available():
            return None
        
        try:
            key = CacheKeys.active_conversation(user_identifier)
            value = self.redis.get(key)
            return int(value) if value else None
        except Exception as e:
            logger.error(f"Error getting active conversation from cache: {e}")
            return None
    
    def set_active_conversation_id(self, user_identifier: str, conversation_id: int) -> bool:
        """
        Set the active conversation ID for a user in cache.
        
        Args:
            user_identifier: User identifier
            conversation_id: Conversation ID to cache
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.active_conversation(user_identifier)
            self.redis.setex(key, self.ttl, str(conversation_id))
            return True
        except Exception as e:
            logger.error(f"Error setting active conversation in cache: {e}")
            return False
    
    def delete_active_conversation(self, user_identifier: str) -> bool:
        """
        Delete the active conversation cache for a user.
        
        Args:
            user_identifier: User identifier
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.active_conversation(user_identifier)
            self.redis.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting active conversation from cache: {e}")
            return False
    
    # Conversation metadata caching
    
    def get_conversation_metadata(self, conversation_id: int) -> Optional[Dict[str, Any]]:
        """
        Get conversation metadata from cache.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            Dictionary with metadata or None if not cached
        """
        if not self._is_available():
            return None
        
        try:
            key = CacheKeys.conversation_metadata(conversation_id)
            data = self.redis.hgetall(key)
            if not data:
                return None
            
            # Convert string values back to appropriate types
            return {
                'user_identifier': data.get('user_identifier'),
                'platform': data.get('platform'),
                'created_at': data.get('created_at'),
                'message_count': int(data.get('message_count', 0))
            }
        except Exception as e:
            logger.error(f"Error getting conversation metadata from cache: {e}")
            return None
    
    def set_conversation_metadata(self, conversation_id: int, user_identifier: str,
                                 platform: str, created_at: datetime, message_count: int) -> bool:
        """
        Set conversation metadata in cache.
        
        Args:
            conversation_id: Conversation ID
            user_identifier: User identifier
            platform: Platform name
            created_at: Creation timestamp
            message_count: Number of messages
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.conversation_metadata(conversation_id)
            data = {
                'user_identifier': user_identifier,
                'platform': platform,
                'created_at': created_at.isoformat(),
                'message_count': str(message_count)
            }
            self.redis.hset(key, mapping=data)
            self.redis.expire(key, self.ttl)
            return True
        except Exception as e:
            logger.error(f"Error setting conversation metadata in cache: {e}")
            return False
    
    def increment_message_count(self, conversation_id: int) -> bool:
        """
        Increment the message count in cached metadata.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.conversation_metadata(conversation_id)
            self.redis.hincrby(key, 'message_count', 1)
            self.redis.expire(key, self.ttl)
            return True
        except Exception as e:
            logger.error(f"Error incrementing message count in cache: {e}")
            return False
    
    # Message list caching
    
    def get_messages(self, conversation_id: int, limit: Optional[int] = None) -> Optional[List[Dict[str, Any]]]:
        """
        Get messages from cache.
        
        Args:
            conversation_id: Conversation ID
            limit: Maximum number of messages to return (None for all)
            
        Returns:
            List of message dictionaries or None if not cached
        """
        if not self._is_available():
            return None
        
        try:
            key = CacheKeys.conversation_messages(conversation_id)
            # Get messages from list (most recent first in Redis)
            count = limit if limit else -1
            messages_json = self.redis.lrange(key, 0, count - 1 if count > 0 else -1)
            
            if not messages_json:
                return None
            
            # Parse JSON and reverse to get chronological order
            messages = [json.loads(msg) for msg in messages_json]
            messages.reverse()  # Oldest to newest
            
            return messages
        except Exception as e:
            logger.error(f"Error getting messages from cache: {e}")
            return None
    
    def add_message(self, conversation_id: int, role: str, content: str, 
                   created_at: datetime, message_id: Optional[int] = None) -> bool:
        """
        Add a message to the cache.
        
        Args:
            conversation_id: Conversation ID
            role: Message role ("user" or "assistant")
            content: Message content
            created_at: Creation timestamp
            message_id: Optional message ID
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.conversation_messages(conversation_id)
            message_data = {
                'role': role,
                'content': content,
                'created_at': created_at.isoformat()
            }
            if message_id is not None:
                message_data['id'] = message_id
            
            # Add to front of list (most recent first)
            self.redis.lpush(key, json.dumps(message_data))
            self.redis.expire(key, self.ttl)
            return True
        except Exception as e:
            logger.error(f"Error adding message to cache: {e}")
            return False
    
    def set_messages(self, conversation_id: int, messages: List[Dict[str, Any]]) -> bool:
        """
        Set the complete message list for a conversation in cache.
        
        Args:
            conversation_id: Conversation ID
            messages: List of message dictionaries (in chronological order)
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            key = CacheKeys.conversation_messages(conversation_id)
            # Delete existing list
            self.redis.delete(key)
            
            if messages:
                # Add messages in reverse order (newest first in Redis)
                for message in reversed(messages):
                    message_data = {
                        'role': message.get('role'),
                        'content': message.get('content'),
                        'created_at': message.get('created_at')
                    }
                    if 'id' in message:
                        message_data['id'] = message['id']
                    self.redis.rpush(key, json.dumps(message_data))
                
                self.redis.expire(key, self.ttl)
            
            return True
        except Exception as e:
            logger.error(f"Error setting messages in cache: {e}")
            return False
    
    def delete_conversation_cache(self, conversation_id: int, user_identifier: Optional[str] = None) -> bool:
        """
        Delete all cache entries for a conversation.
        
        Args:
            conversation_id: Conversation ID
            user_identifier: Optional user identifier to also clear active conversation
            
        Returns:
            True if successful, False otherwise
        """
        if not self._is_available():
            return False
        
        try:
            keys_to_delete = [
                CacheKeys.conversation_metadata(conversation_id),
                CacheKeys.conversation_messages(conversation_id)
            ]
            
            if user_identifier:
                keys_to_delete.append(CacheKeys.active_conversation(user_identifier))
            
            self.redis.delete(*keys_to_delete)
            return True
        except Exception as e:
            logger.error(f"Error deleting conversation cache: {e}")
            return False
