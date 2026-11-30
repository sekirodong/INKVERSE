"""
Cache Key Naming Convention Module
Provides centralized cache key generation for consistent naming across the application.
Requirements: 9.4
"""


class CacheKeys:
    """
    Centralized cache key generation following the pattern: {namespace}:{entity}:{id}:{field}
    
    This ensures consistent naming across the application and makes cache management easier.
    """
    
    # Namespace prefixes
    CONVERSATION_PREFIX = "conv"
    SESSION_PREFIX = "session"
    CAPTCHA_PREFIX = "captcha"
    EMAIL_PREFIX = "email"
    
    @staticmethod
    def active_conversation(user_identifier: str) -> str:
        """
        Generate cache key for user's active conversation ID.
        
        Args:
            user_identifier: User identifier (e.g., "wecom:user_id")
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.active_conversation("wecom:user123")
            'conv:active:wecom:user123'
        """
        return f"{CacheKeys.CONVERSATION_PREFIX}:active:{user_identifier}"
    
    @staticmethod
    def conversation_metadata(conversation_id: int) -> str:
        """
        Generate cache key for conversation metadata.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.conversation_metadata(42)
            'conv:meta:42'
        """
        return f"{CacheKeys.CONVERSATION_PREFIX}:meta:{conversation_id}"
    
    @staticmethod
    def conversation_messages(conversation_id: int) -> str:
        """
        Generate cache key for conversation messages list.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.conversation_messages(42)
            'conv:msgs:42'
        """
        return f"{CacheKeys.CONVERSATION_PREFIX}:msgs:{conversation_id}"
    
    @staticmethod
    def message_count(conversation_id: int) -> str:
        """
        Generate cache key for conversation message count.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.message_count(42)
            'conv:count:42'
        """
        return f"{CacheKeys.CONVERSATION_PREFIX}:count:{conversation_id}"
    
    @staticmethod
    def user_session(token: str) -> str:
        """
        Generate cache key for user session data.
        
        Args:
            token: Session token
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.user_session("abc123xyz")
            'session:abc123xyz'
        """
        return f"{CacheKeys.SESSION_PREFIX}:{token}"
    
    @staticmethod
    def captcha(captcha_id: str) -> str:
        """
        Generate cache key for captcha data.
        
        Args:
            captcha_id: Captcha identifier
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.captcha("cap_12345")
            'captcha:cap_12345'
        """
        return f"{CacheKeys.CAPTCHA_PREFIX}:{captcha_id}"
    
    @staticmethod
    def email_code(email: str, purpose: str) -> str:
        """
        Generate cache key for email verification code.
        
        Args:
            email: Email address
            purpose: Purpose of the code (e.g., "register", "login", "reset")
            
        Returns:
            Cache key string
            
        Example:
            >>> CacheKeys.email_code("user@example.com", "register")
            'email:code:user@example.com:register'
        """
        return f"{CacheKeys.EMAIL_PREFIX}:code:{email}:{purpose}"
    
    @staticmethod
    def conversation_pattern(conversation_id: int) -> str:
        """
        Generate pattern to match all cache keys for a conversation.
        Useful for bulk deletion operations.
        
        Args:
            conversation_id: Conversation ID
            
        Returns:
            Cache key pattern string
            
        Example:
            >>> CacheKeys.conversation_pattern(42)
            'conv:*:42'
        """
        return f"{CacheKeys.CONVERSATION_PREFIX}:*:{conversation_id}"
