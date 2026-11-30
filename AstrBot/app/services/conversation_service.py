"""
Conversation Service - Business logic layer for conversation management
Implements conversation and message operations with dual storage (Redis + PostgreSQL).
Requirements: 1.1, 1.2, 1.4, 2.1, 2.2, 3.1, 3.2, 6.2, 6.3, 6.4, 9.2
"""
import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.exc import SQLAlchemyError

from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository
from app.services.cache_service import CacheService
from app.models.conversation import Conversation
from app.models.message import Message
from app.extensions import db

logger = logging.getLogger(__name__)


class ConversationService:
    """Service for managing conversations with dual storage (Redis + PostgreSQL)."""
    
    def __init__(self, cache_service: Optional[CacheService] = None):
        """
        Initialize conversation service.
        
        Args:
            cache_service: Optional CacheService instance (creates default if None)
        """
        self.cache = cache_service if cache_service is not None else CacheService()
    
    def get_or_create_conversation(self, user_identifier: str, platform: str, user_id: Optional[int] = None) -> Conversation:
        """
        Get or create user's active conversation.
        
        Flow:
        1. Try to get conversation ID from Redis cache
        2. If cache miss, query database for active conversation
        3. If no active conversation exists, create new one
        4. Update Redis cache
        
        Args:
            user_identifier: User identifier (e.g., "wecom:user_id")
            platform: Platform name ("wecom", "wechat_mp", "public", "web")
            user_id: Optional user ID for web platform users
            
        Returns:
            Active Conversation instance
            
        Requirements: 1.1, 1.2, 3.1, 3.2
        """
        # Try cache first
        cached_id = self.cache.get_active_conversation_id(user_identifier)
        if cached_id:
            conversation = ConversationRepository.get_by_id(cached_id)
            if conversation and conversation.is_active:
                return conversation
        
        # Cache miss or invalid - query database
        conversation = ConversationRepository.get_active_conversation(user_identifier)
        
        # Create new conversation if none exists
        if not conversation:
            try:
                conversation = ConversationRepository.create_conversation(user_identifier, platform)
                # Set user_id for web platform users
                if user_id is not None:
                    conversation.user_id = user_id
                    db.session.commit()
                logger.info(f"Created new conversation {conversation.id} for {user_identifier}")
            except SQLAlchemyError as e:
                logger.error(f"Database error creating conversation: {e}")
                raise
        
        # Update cache
        self.cache.set_active_conversation_id(user_identifier, conversation.id)
        self.cache.set_conversation_metadata(
            conversation.id,
            conversation.user_identifier,
            conversation.platform,
            conversation.created_at,
            conversation.message_count
        )
        
        return conversation
    
    def add_message(self, conversation_id: int, role: str, content: str, 
                   token_count: Optional[int] = None) -> Optional[Message]:
        """
        Add a message to a conversation with dual storage.
        
        Flow:
        1. Save message to database
        2. Update Redis cache
        3. Increment message count in both storages
        4. Handle partial failures gracefully
        
        Args:
            conversation_id: ID of the conversation
            role: Message role ("user" or "assistant")
            content: Message content
            token_count: Optional token count
            
        Returns:
            Created Message instance or None if database save failed
            
        Requirements: 1.4, 3.1, 6.4
        """
        db_success = False
        redis_success = False
        message = None
        
        # Try to save to database first
        try:
            message = MessageRepository.add_message(conversation_id, role, content, token_count)
            ConversationRepository.increment_message_count(conversation_id)
            db_success = True
            logger.debug(f"Saved message {message.id} to database")
        except SQLAlchemyError as e:
            logger.error(f"Database error saving message: {e}")
            db.session.rollback()
        
        # Try to save to Redis cache
        if message:
            try:
                redis_success = self.cache.add_message(
                    conversation_id,
                    role,
                    content,
                    message.created_at,
                    message.id
                )
                if redis_success:
                    self.cache.increment_message_count(conversation_id)
                    logger.debug(f"Cached message {message.id} in Redis")
            except Exception as e:
                logger.error(f"Redis error caching message: {e}")
        
        # Partial failure tolerance: succeed if at least one storage worked
        if db_success or redis_success:
            return message
        else:
            logger.error("Failed to save message to both database and cache")
            return None
    
    def get_context_messages(self, conversation_id: int, max_messages: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get messages for LLM context with cache fallback.
        
        Flow:
        1. Try to get messages from Redis cache
        2. If cache miss, load from database
        3. Update cache with loaded messages
        4. Return formatted message list
        
        Args:
            conversation_id: ID of the conversation
            max_messages: Maximum number of recent messages to return (uses Config.CONVERSATION_CONTEXT_WINDOW if None)
            
        Returns:
            List of message dictionaries with 'role' and 'content' keys
            
        Requirements: 1.1, 3.2, 4.2
        """
        from app.config import Config
        
        # Use config value if not specified
        if max_messages is None:
            max_messages = Config.CONVERSATION_CONTEXT_WINDOW
        # Try cache first
        messages = self.cache.get_messages(conversation_id, limit=max_messages)
        
        if messages is None:
            # Cache miss - load from database
            logger.debug(f"Cache miss for conversation {conversation_id}, loading from database")
            try:
                message_models = MessageRepository.get_recent_messages(conversation_id, limit=max_messages)
                
                # Convert to dict format
                messages = [
                    {
                        'id': msg.id,
                        'role': msg.role,
                        'content': msg.content,
                        'created_at': msg.created_at.isoformat()
                    }
                    for msg in message_models
                ]
                
                # Update cache for future requests
                if messages:
                    self.cache.set_messages(conversation_id, messages)
                    logger.debug(f"Cached {len(messages)} messages for conversation {conversation_id}")
                
            except SQLAlchemyError as e:
                logger.error(f"Database error loading messages: {e}")
                return []
        
        return messages if messages else []
    
    def create_new_conversation(self, user_identifier: str, platform: str, user_id: Optional[int] = None) -> Conversation:
        """
        Create a new conversation and end the current active one.
        
        Flow:
        1. Get current active conversation
        2. End current conversation (set ended_at, is_active=False)
        3. Create new conversation
        4. Update Redis cache
        
        Args:
            user_identifier: User identifier
            platform: Platform name
            user_id: Optional user ID for web platform users
            
        Returns:
            Newly created Conversation instance
            
        Requirements: 2.1, 2.2, 2.4
        """
        # End current active conversation if exists
        current_conversation = ConversationRepository.get_active_conversation(user_identifier)
        if current_conversation:
            try:
                ConversationRepository.end_conversation(current_conversation.id)
                logger.info(f"Ended conversation {current_conversation.id} for {user_identifier}")
                
                # Clear cache for old conversation
                self.cache.delete_conversation_cache(current_conversation.id, user_identifier)
            except SQLAlchemyError as e:
                logger.error(f"Error ending conversation: {e}")
                # Continue anyway to create new conversation
        
        # Create new conversation
        try:
            new_conversation = ConversationRepository.create_conversation(user_identifier, platform)
            # Set user_id for web platform users
            if user_id is not None:
                new_conversation.user_id = user_id
                db.session.commit()
            logger.info(f"Created new conversation {new_conversation.id} for {user_identifier}")
            
            # Update cache
            self.cache.set_active_conversation_id(user_identifier, new_conversation.id)
            self.cache.set_conversation_metadata(
                new_conversation.id,
                new_conversation.user_identifier,
                new_conversation.platform,
                new_conversation.created_at,
                new_conversation.message_count
            )
            
            return new_conversation
        except SQLAlchemyError as e:
            logger.error(f"Database error creating new conversation: {e}")
            raise
    
    def get_conversation_summary(self, conversation_id: int) -> Optional[Dict[str, Any]]:
        """
        Get conversation summary with metadata and last message.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            Dictionary with conversation summary or None if not found
            
        Requirements: 4.2
        """
        try:
            conversation = ConversationRepository.get_by_id(conversation_id)
            if not conversation:
                return None
            
            # Get last message
            messages = MessageRepository.get_conversation_messages(conversation_id)
            last_message = messages[-1] if messages else None
            
            return {
                'id': conversation.id,
                'created_at': conversation.created_at.isoformat(),
                'message_count': conversation.message_count,
                'last_message': {
                    'role': last_message.role,
                    'content': last_message.content[:100],  # Truncate for summary
                    'created_at': last_message.created_at.isoformat()
                } if last_message else None,
                'is_active': conversation.is_active,
                'ended_at': conversation.ended_at.isoformat() if conversation.ended_at else None
            }
        except SQLAlchemyError as e:
            logger.error(f"Database error getting conversation summary: {e}")
            return None
    
    def get_user_history(self, user_identifier: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get user's conversation history with summaries.
        
        Optimized to avoid N+1 queries by batch loading messages.
        
        Args:
            user_identifier: User identifier
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversation summary dictionaries
            
        Requirements: 4.1, 4.4, 3.3
        """
        try:
            conversations = ConversationRepository.get_user_conversations(user_identifier, limit=limit)
            
            if not conversations:
                return []
            
            # Batch load all messages for all conversations to avoid N+1 queries
            conversation_ids = [conv.id for conv in conversations]
            all_messages = MessageRepository.get_conversation_messages_batch(conversation_ids)
            
            # Create a dictionary for O(1) lookup of last message by conversation_id
            last_message_map = {}
            for conv_id, messages in all_messages.items():
                if messages:
                    last_message_map[conv_id] = messages[-1]
            
            # Build summaries using the pre-loaded data
            summaries = []
            for conversation in conversations:
                last_message = last_message_map.get(conversation.id)
                
                summaries.append({
                    'id': conversation.id,
                    'created_at': conversation.created_at.isoformat(),
                    'message_count': conversation.message_count,
                    'last_message': {
                        'role': last_message.role,
                        'content': last_message.content[:100],  # Truncate for summary
                        'created_at': last_message.created_at.isoformat()
                    } if last_message else None,
                    'is_active': conversation.is_active,
                    'ended_at': conversation.ended_at.isoformat() if conversation.ended_at else None
                })
            
            return summaries
        except SQLAlchemyError as e:
            logger.error(f"Database error getting user history: {e}")
            return []

    def invalidate_conversation_cache(self, conversation_id: int, user_identifier: Optional[str] = None) -> bool:
        """
        Explicitly invalidate all cache entries for a conversation.
        
        This method should be called when conversation data is updated outside
        of the normal service methods (e.g., direct database updates).
        
        Args:
            conversation_id: ID of the conversation
            user_identifier: Optional user identifier to also clear active conversation cache
            
        Returns:
            True if cache invalidation was successful, False otherwise
            
        Requirements: 9.2
        """
        try:
            success = self.cache.delete_conversation_cache(conversation_id, user_identifier)
            if success:
                logger.info(f"Invalidated cache for conversation {conversation_id}")
            else:
                logger.warning(f"Failed to invalidate cache for conversation {conversation_id}")
            return success
        except Exception as e:
            logger.error(f"Error invalidating conversation cache: {e}")
            return False
    
    def end_conversation(self, conversation_id: int, user_identifier: Optional[str] = None) -> bool:
        """
        End a conversation and invalidate its cache.
        
        This is a convenience method that combines ending a conversation
        with proper cache invalidation.
        
        Args:
            conversation_id: ID of the conversation to end
            user_identifier: Optional user identifier for cache invalidation
            
        Returns:
            True if successful, False otherwise
            
        Requirements: 9.2
        """
        try:
            # End conversation in database
            ConversationRepository.end_conversation(conversation_id)
            logger.info(f"Ended conversation {conversation_id}")
            
            # Invalidate cache
            self.invalidate_conversation_cache(conversation_id, user_identifier)
            
            return True
        except SQLAlchemyError as e:
            logger.error(f"Database error ending conversation: {e}")
            return False
