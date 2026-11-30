"""
Message Repository - Data access layer for Message model
Implements CRUD operations and queries for messages.
Requirements: 1.1, 1.2, 2.1, 4.1, 4.3, 5.3, 3.3
"""
from typing import List, Dict
from app.extensions import db
from app.models.message import Message


class MessageRepository:
    """Repository for Message data access operations."""
    
    @staticmethod
    def add_message(conversation_id: int, role: str, content: str, token_count: int = None) -> Message:
        """
        Add a message to a conversation.
        
        Args:
            conversation_id: ID of the conversation
            role: Message role ("user" or "assistant")
            content: Message content
            token_count: Optional token count
            
        Returns:
            Created Message instance
        """
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            token_count=token_count
        )
        db.session.add(message)
        db.session.commit()
        return message
    
    @staticmethod
    def get_recent_messages(conversation_id: int, limit: int = 10) -> List[Message]:
        """
        Get the most recent messages from a conversation.
        
        Args:
            conversation_id: ID of the conversation
            limit: Maximum number of messages to return
            
        Returns:
            List of Message instances, ordered by created_at ascending
        """
        # Get the most recent messages, but return them in chronological order
        messages = Message.query.filter_by(
            conversation_id=conversation_id
        ).order_by(
            Message.created_at.desc()
        ).limit(limit).all()
        
        # Reverse to get chronological order (oldest to newest)
        return list(reversed(messages))
    
    @staticmethod
    def get_conversation_messages(conversation_id: int) -> List[Message]:
        """
        Get all messages from a conversation in chronological order.
        
        Args:
            conversation_id: ID of the conversation
            
        Returns:
            List of Message instances, ordered by created_at ascending
        """
        return Message.query.filter_by(
            conversation_id=conversation_id
        ).order_by(
            Message.created_at.asc()
        ).all()
    
    @staticmethod
    def get_conversation_messages_batch(conversation_ids: List[int]) -> Dict[int, List[Message]]:
        """
        Batch load messages for multiple conversations to avoid N+1 queries.
        
        This method uses a single query to load all messages for multiple conversations,
        then groups them by conversation_id using a dictionary for O(1) lookup.
        
        Args:
            conversation_ids: List of conversation IDs
            
        Returns:
            Dictionary mapping conversation_id to list of messages (chronological order)
            
        Requirements: 3.3
        """
        if not conversation_ids:
            return {}
        
        # Single query to load all messages for all conversations
        all_messages = Message.query.filter(
            Message.conversation_id.in_(conversation_ids)
        ).order_by(
            Message.conversation_id.asc(),
            Message.created_at.asc()
        ).all()
        
        # Group messages by conversation_id using dictionary for O(1) lookup
        messages_by_conversation = {}
        for message in all_messages:
            if message.conversation_id not in messages_by_conversation:
                messages_by_conversation[message.conversation_id] = []
            messages_by_conversation[message.conversation_id].append(message)
        
        return messages_by_conversation
