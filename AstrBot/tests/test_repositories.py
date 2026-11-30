"""
Unit tests for Repository layer.
Tests conversation and message CRUD operations using in-memory SQLite database.
Requirements: 1.2, 2.1, 4.1
"""
import pytest
from datetime import datetime
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository
from app.models.conversation import Conversation
from app.models.message import Message


class TestConversationRepository:
    """Test ConversationRepository CRUD operations."""
    
    def test_create_conversation(self, db, session):
        """Test creating a new conversation."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:test_user_123",
            platform="wecom"
        )
        
        assert conversation.id is not None
        assert conversation.user_identifier == "wecom:test_user_123"
        assert conversation.platform == "wecom"
        assert conversation.is_active is True
        assert conversation.message_count == 0
    
    def test_get_active_conversation_exists(self, db, session):
        """Test retrieving an active conversation that exists."""
        # Create a conversation
        created = ConversationRepository.create_conversation(
            user_identifier="wecom:user_456",
            platform="wecom"
        )
        
        # Retrieve it
        retrieved = ConversationRepository.get_active_conversation("wecom:user_456")
        
        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.user_identifier == "wecom:user_456"
        assert retrieved.is_active is True
    
    def test_get_active_conversation_not_exists(self, db, session):
        """Test retrieving an active conversation that doesn't exist."""
        result = ConversationRepository.get_active_conversation("wecom:nonexistent")
        assert result is None
    
    def test_get_active_conversation_only_returns_active(self, db, session):
        """Test that get_active_conversation only returns active conversations."""
        # Create and end a conversation
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:user_789",
            platform="wecom"
        )
        ConversationRepository.end_conversation(conversation.id)
        
        # Try to retrieve it as active
        result = ConversationRepository.get_active_conversation("wecom:user_789")
        assert result is None
    
    def test_end_conversation(self, db, session):
        """Test ending a conversation."""
        # Create a conversation
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:user_end",
            platform="wecom"
        )
        
        assert conversation.is_active is True
        assert conversation.ended_at is None
        
        # End it
        ConversationRepository.end_conversation(conversation.id)
        
        # Verify it's ended
        session.refresh(conversation)
        assert conversation.is_active is False
        assert conversation.ended_at is not None
        assert isinstance(conversation.ended_at, datetime)
    
    def test_get_user_conversations(self, db, session):
        """Test retrieving user's conversation history."""
        user_id = "wecom:history_user"
        
        # Create multiple conversations
        conv1 = ConversationRepository.create_conversation(user_id, "wecom")
        conv2 = ConversationRepository.create_conversation(user_id, "wecom")
        conv3 = ConversationRepository.create_conversation(user_id, "wecom")
        
        # Retrieve history
        conversations = ConversationRepository.get_user_conversations(user_id)
        
        assert len(conversations) == 3
        # Should be ordered by most recent first (check by created_at instead of ID)
        assert conversations[0].created_at >= conversations[1].created_at >= conversations[2].created_at
        # Verify all three conversations are present
        conv_ids = {c.id for c in conversations}
        assert conv1.id in conv_ids
        assert conv2.id in conv_ids
        assert conv3.id in conv_ids
    
    def test_get_user_conversations_with_limit(self, db, session):
        """Test that conversation history respects limit parameter."""
        user_id = "wecom:limit_user"
        
        # Create 5 conversations
        for i in range(5):
            ConversationRepository.create_conversation(user_id, "wecom")
        
        # Retrieve with limit of 3
        conversations = ConversationRepository.get_user_conversations(user_id, limit=3)
        
        assert len(conversations) == 3
    
    def test_get_user_conversations_empty(self, db, session):
        """Test retrieving conversations for user with no history."""
        conversations = ConversationRepository.get_user_conversations("wecom:no_history")
        assert len(conversations) == 0
    
    def test_increment_message_count(self, db, session):
        """Test incrementing message count."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:count_user",
            platform="wecom"
        )
        
        assert conversation.message_count == 0
        
        # Increment once
        ConversationRepository.increment_message_count(conversation.id)
        session.refresh(conversation)
        assert conversation.message_count == 1
        
        # Increment again
        ConversationRepository.increment_message_count(conversation.id)
        session.refresh(conversation)
        assert conversation.message_count == 2
    
    def test_get_by_id_exists(self, db, session):
        """Test retrieving conversation by ID."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:id_user",
            platform="wecom"
        )
        
        retrieved = ConversationRepository.get_by_id(conversation.id)
        
        assert retrieved is not None
        assert retrieved.id == conversation.id
        assert retrieved.user_identifier == "wecom:id_user"
    
    def test_get_by_id_not_exists(self, db, session):
        """Test retrieving non-existent conversation by ID."""
        result = ConversationRepository.get_by_id(99999)
        assert result is None
    
    def test_platform_isolation(self, db, session):
        """Test that different platforms maintain separate conversations."""
        # Create conversations for same user on different platforms
        wecom_conv = ConversationRepository.create_conversation(
            user_identifier="wecom:user_123",
            platform="wecom"
        )
        wechat_conv = ConversationRepository.create_conversation(
            user_identifier="wechat_mp:user_123",
            platform="wechat_mp"
        )
        
        # Verify they are separate
        assert wecom_conv.id != wechat_conv.id
        
        # Verify retrieval is isolated
        wecom_active = ConversationRepository.get_active_conversation("wecom:user_123")
        wechat_active = ConversationRepository.get_active_conversation("wechat_mp:user_123")
        
        assert wecom_active.id == wecom_conv.id
        assert wechat_active.id == wechat_conv.id


class TestMessageRepository:
    """Test MessageRepository CRUD operations."""
    
    def test_add_message(self, db, session):
        """Test adding a message to a conversation."""
        # Create a conversation first
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:msg_user",
            platform="wecom"
        )
        
        # Add a message
        message = MessageRepository.add_message(
            conversation_id=conversation.id,
            role="user",
            content="Hello, this is a test message"
        )
        
        assert message.id is not None
        assert message.conversation_id == conversation.id
        assert message.role == "user"
        assert message.content == "Hello, this is a test message"
        assert message.created_at is not None
        assert message.token_count is None
    
    def test_add_message_with_token_count(self, db, session):
        """Test adding a message with token count."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:token_user",
            platform="wecom"
        )
        
        message = MessageRepository.add_message(
            conversation_id=conversation.id,
            role="assistant",
            content="AI response",
            token_count=50
        )
        
        assert message.token_count == 50
    
    def test_get_conversation_messages(self, db, session):
        """Test retrieving all messages from a conversation."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:all_msg_user",
            platform="wecom"
        )
        
        # Add multiple messages
        msg1 = MessageRepository.add_message(conversation.id, "user", "First")
        msg2 = MessageRepository.add_message(conversation.id, "assistant", "Second")
        msg3 = MessageRepository.add_message(conversation.id, "user", "Third")
        
        # Retrieve all messages
        messages = MessageRepository.get_conversation_messages(conversation.id)
        
        assert len(messages) == 3
        assert messages[0].id == msg1.id
        assert messages[1].id == msg2.id
        assert messages[2].id == msg3.id
        assert messages[0].content == "First"
        assert messages[1].content == "Second"
        assert messages[2].content == "Third"
    
    def test_get_conversation_messages_empty(self, db, session):
        """Test retrieving messages from conversation with no messages."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:empty_user",
            platform="wecom"
        )
        
        messages = MessageRepository.get_conversation_messages(conversation.id)
        assert len(messages) == 0
    
    def test_get_recent_messages(self, db, session):
        """Test retrieving recent messages with limit."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:recent_user",
            platform="wecom"
        )
        
        # Add 5 messages
        for i in range(5):
            MessageRepository.add_message(
                conversation.id,
                "user" if i % 2 == 0 else "assistant",
                f"Message {i+1}"
            )
        
        # Get recent 3 messages
        messages = MessageRepository.get_recent_messages(conversation.id, limit=3)
        
        assert len(messages) == 3
        # Should be in chronological order (oldest to newest of the recent ones)
        assert messages[0].content == "Message 3"
        assert messages[1].content == "Message 4"
        assert messages[2].content == "Message 5"
    
    def test_get_recent_messages_chronological_order(self, db, session):
        """Test that recent messages are returned in chronological order."""
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:order_user",
            platform="wecom"
        )
        
        # Add messages
        msg1 = MessageRepository.add_message(conversation.id, "user", "First")
        msg2 = MessageRepository.add_message(conversation.id, "assistant", "Second")
        msg3 = MessageRepository.add_message(conversation.id, "user", "Third")
        
        messages = MessageRepository.get_recent_messages(conversation.id, limit=10)
        
        # Verify chronological order
        assert len(messages) == 3
        assert messages[0].created_at <= messages[1].created_at <= messages[2].created_at
        assert messages[0].content == "First"
        assert messages[1].content == "Second"
        assert messages[2].content == "Third"


class TestRepositoryIntegration:
    """Test integration between ConversationRepository and MessageRepository."""
    
    def test_conversation_with_messages_workflow(self, db, session):
        """Test complete workflow of creating conversation and adding messages."""
        # Create conversation
        conversation = ConversationRepository.create_conversation(
            user_identifier="wecom:workflow_user",
            platform="wecom"
        )
        
        # Add user message
        user_msg = MessageRepository.add_message(
            conversation.id,
            "user",
            "Hello AI"
        )
        ConversationRepository.increment_message_count(conversation.id)
        
        # Add assistant message
        ai_msg = MessageRepository.add_message(
            conversation.id,
            "assistant",
            "Hello! How can I help you?"
        )
        ConversationRepository.increment_message_count(conversation.id)
        
        # Verify conversation state
        session.refresh(conversation)
        assert conversation.message_count == 2
        
        # Verify messages
        messages = MessageRepository.get_conversation_messages(conversation.id)
        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[1].role == "assistant"
    
    def test_multiple_conversations_per_user(self, db, session):
        """Test that a user can have multiple conversations."""
        user_id = "wecom:multi_conv_user"
        
        # Create first conversation with messages
        conv1 = ConversationRepository.create_conversation(user_id, "wecom")
        MessageRepository.add_message(conv1.id, "user", "First conversation")
        
        # End first conversation
        ConversationRepository.end_conversation(conv1.id)
        
        # Create second conversation with messages
        conv2 = ConversationRepository.create_conversation(user_id, "wecom")
        MessageRepository.add_message(conv2.id, "user", "Second conversation")
        
        # Verify only second is active
        active = ConversationRepository.get_active_conversation(user_id)
        assert active.id == conv2.id
        
        # Verify both exist in history
        history = ConversationRepository.get_user_conversations(user_id)
        assert len(history) == 2
