"""
Conversation Repository - Data access layer for Conversation model
Implements CRUD operations and queries for conversations.
Requirements: 1.1, 1.2, 2.1, 4.1, 4.3, 5.3
"""
from typing import Optional, List
from datetime import datetime
from app.extensions import db
from app.models.conversation import Conversation


class ConversationRepository:
    """Repository for Conversation data access operations."""
    
    @staticmethod
    def get_active_conversation(user_identifier: str) -> Optional[Conversation]:
        """
        Get the active conversation for a user.
        
        Args:
            user_identifier: User identifier (e.g., "wecom:user_id")
            
        Returns:
            Active Conversation or None if not found
        """
        return Conversation.query.filter_by(
            user_identifier=user_identifier,
            is_active=True
        ).first()
    
    @staticmethod
    def create_conversation(user_identifier: str, platform: str) -> Conversation:
        """
        Create a new conversation.
        
        Args:
            user_identifier: User identifier (e.g., "wecom:user_id")
            platform: Platform name ("wecom", "wechat_mp", "public")
            
        Returns:
            Created Conversation instance
        """
        conversation = Conversation(
            user_identifier=user_identifier,
            platform=platform
        )
        db.session.add(conversation)
        db.session.commit()
        return conversation
    
    @staticmethod
    def end_conversation(conversation_id: int) -> None:
        """
        End a conversation by setting ended_at and is_active=False.
        
        Args:
            conversation_id: ID of the conversation to end
        """
        conversation = Conversation.query.get(conversation_id)
        if conversation:
            conversation.ended_at = datetime.utcnow()
            conversation.is_active = False
            db.session.commit()
    
    @staticmethod
    def get_user_conversations(user_identifier: str, limit: int = 10) -> List[Conversation]:
        """
        Get user's conversation history, ordered by most recent first.
        
        Args:
            user_identifier: User identifier
            limit: Maximum number of conversations to return
            
        Returns:
            List of Conversation instances
        """
        return Conversation.query.filter_by(
            user_identifier=user_identifier
        ).order_by(
            Conversation.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def increment_message_count(conversation_id: int) -> None:
        """
        Increment the message count for a conversation.
        
        Args:
            conversation_id: ID of the conversation
        """
        conversation = Conversation.query.get(conversation_id)
        if conversation:
            conversation.message_count += 1
            db.session.commit()
    
    @staticmethod
    def get_by_id(conversation_id: int) -> Optional[Conversation]:
        """
        Get a conversation by ID.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            Conversation instance or None if not found
        """
        return Conversation.query.get(conversation_id)
    
    @staticmethod
    def update_conversation(conversation: Conversation) -> None:
        """
        Update a conversation instance.
        
        Args:
            conversation: Conversation instance to update
        """
        db.session.commit()
    
    @staticmethod
    def get_active_conversation_count() -> int:
        """
        Get the count of all active conversations across all users.
        
        Returns:
            Number of active conversations
        """
        return Conversation.query.filter_by(is_active=True).count()
