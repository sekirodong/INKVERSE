"""
Unit tests for Conversation and Message models.
Tests model creation, field validation, relationships, and default values.
Requirements: 1.2, 2.4
"""
from datetime import datetime
import pytest
from app.models.conversation import Conversation
from app.models.message import Message


class TestConversationModel:
    """Test Conversation model creation and field validation."""
    
    def test_create_conversation_with_required_fields(self, db, session):
        """Test creating a conversation with all required fields."""
        conversation = Conversation(
            user_identifier="wecom:test_user_123",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        assert conversation.id is not None
        assert conversation.user_identifier == "wecom:test_user_123"
        assert conversation.platform == "wecom"
        assert conversation.is_active is True
        assert conversation.message_count == 0
        assert conversation.created_at is not None
        assert conversation.updated_at is not None
        assert conversation.ended_at is None
    
    def test_conversation_default_values(self, db, session):
        """Test that default values are set correctly."""
        conversation = Conversation(
            user_identifier="wechat_mp:openid_456",
            platform="wechat_mp"
        )
        session.add(conversation)
        session.commit()
        
        # Test default values
        assert conversation.is_active is True
        assert conversation.message_count == 0
        assert isinstance(conversation.created_at, datetime)
        assert isinstance(conversation.updated_at, datetime)
        assert conversation.ended_at is None
    
    def test_conversation_with_wechat_mp_platform(self, db, session):
        """Test creating conversation for WeChat MP platform."""
        conversation = Conversation(
            user_identifier="wechat_mp:openid_789",
            platform="wechat_mp"
        )
        session.add(conversation)
        session.commit()
        
        assert conversation.user_identifier == "wechat_mp:openid_789"
        assert conversation.platform == "wechat_mp"
    
    def test_conversation_with_public_platform(self, db, session):
        """Test creating conversation for public API platform."""
        conversation = Conversation(
            user_identifier="public:user_abc",
            platform="public"
        )
        session.add(conversation)
        session.commit()
        
        assert conversation.user_identifier == "public:user_abc"
        assert conversation.platform == "public"
    
    def test_conversation_ended_at_can_be_set(self, db, session):
        """Test that ended_at can be set when ending a conversation."""
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # End the conversation
        end_time = datetime.utcnow()
        conversation.ended_at = end_time
        conversation.is_active = False
        session.commit()
        
        assert conversation.ended_at == end_time
        assert conversation.is_active is False
    
    def test_conversation_message_count_can_be_updated(self, db, session):
        """Test that message_count can be incremented."""
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # Increment message count
        conversation.message_count += 1
        session.commit()
        
        assert conversation.message_count == 1


class TestMessageModel:
    """Test Message model creation and field validation."""
    
    def test_create_message_with_required_fields(self, db, session):
        """Test creating a message with all required fields."""
        # First create a conversation
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # Create a message
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content="Hello, this is a test message"
        )
        session.add(message)
        session.commit()
        
        assert message.id is not None
        assert message.conversation_id == conversation.id
        assert message.role == "user"
        assert message.content == "Hello, this is a test message"
        assert message.created_at is not None
        assert message.token_count is None
    
    def test_message_with_assistant_role(self, db, session):
        """Test creating a message with assistant role."""
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="This is an AI response"
        )
        session.add(message)
        session.commit()
        
        assert message.role == "assistant"
        assert message.content == "This is an AI response"
    
    def test_message_with_token_count(self, db, session):
        """Test creating a message with token count."""
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content="Test message",
            token_count=50
        )
        session.add(message)
        session.commit()
        
        assert message.token_count == 50
    
    def test_message_created_at_default(self, db, session):
        """Test that created_at is set automatically."""
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content="Test"
        )
        session.add(message)
        session.commit()
        
        assert isinstance(message.created_at, datetime)


class TestConversationMessageRelationship:
    """Test the relationship between Conversation and Message models."""
    
    def test_conversation_messages_relationship(self, db, session):
        """Test that messages can be accessed through conversation.messages."""
        # Create conversation
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # Create messages
        message1 = Message(
            conversation_id=conversation.id,
            role="user",
            content="First message"
        )
        message2 = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="Second message"
        )
        session.add(message1)
        session.add(message2)
        session.commit()
        
        # Test relationship
        messages = conversation.messages.all()
        assert len(messages) == 2
        assert messages[0].content == "First message"
        assert messages[1].content == "Second message"
    
    def test_message_conversation_backref(self, db, session):
        """Test that conversation can be accessed through message.conversation."""
        # Create conversation
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # Create message
        message = Message(
            conversation_id=conversation.id,
            role="user",
            content="Test message"
        )
        session.add(message)
        session.commit()
        
        # Test backref
        assert message.conversation.id == conversation.id
        assert message.conversation.user_identifier == "wecom:test_user"
    
    def test_messages_ordered_by_created_at(self, db, session):
        """Test that messages are ordered by created_at timestamp."""
        # Create conversation
        conversation = Conversation(
            user_identifier="wecom:test_user",
            platform="wecom"
        )
        session.add(conversation)
        session.commit()
        
        # Create messages with different timestamps
        import time
        message1 = Message(
            conversation_id=conversation.id,
            role="user",
            content="First"
        )
        session.add(message1)
        session.commit()
        
        time.sleep(0.01)  # Small delay to ensure different timestamps
        
        message2 = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="Second"
        )
        session.add(message2)
        session.commit()
        
        time.sleep(0.01)
        
        message3 = Message(
            conversation_id=conversation.id,
            role="user",
            content="Third"
        )
        session.add(message3)
        session.commit()
        
        # Verify order
        messages = conversation.messages.all()
        assert len(messages) == 3
        assert messages[0].content == "First"
        assert messages[1].content == "Second"
        assert messages[2].content == "Third"
        assert messages[0].created_at <= messages[1].created_at <= messages[2].created_at
