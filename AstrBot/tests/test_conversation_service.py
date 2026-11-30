"""
Unit tests for ConversationService.
Tests conversation and message operations with mocked Repository and Redis.
Requirements: 1.1, 1.2, 1.4, 2.1
"""
import pytest
from datetime import datetime
from fakeredis import FakeRedis

from app.services.conversation_service import ConversationService
from app.services.cache_service import CacheService
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository


@pytest.fixture
def fake_redis():
    """Create a fake Redis client for testing."""
    return FakeRedis(decode_responses=True)


@pytest.fixture
def cache_service(fake_redis):
    """Create a CacheService instance with fake Redis."""
    return CacheService(redis_client=fake_redis, ttl=3600)


@pytest.fixture
def conversation_service(cache_service):
    """Create a ConversationService instance with fake cache."""
    return ConversationService(cache_service=cache_service)


class TestGetOrCreateConversation:
    """Tests for get_or_create_conversation method."""
    
    def test_get_existing_conversation_from_cache(self, conversation_service, cache_service, db, session):
        """Test getting existing conversation from cache."""
        user_id = "wecom:test_user"
        platform = "wecom"
        
        # Create a conversation in database
        conversation = ConversationRepository.create_conversation(user_id, platform)
        
        # Cache it
        cache_service.set_active_conversation_id(user_id, conversation.id)
        
        # Get or create should return the cached conversation
        result = conversation_service.get_or_create_conversation(user_id, platform)
        
        assert result.id == conversation.id
        assert result.user_identifier == user_id
        assert result.is_active is True
    
    def test_get_existing_conversation_cache_miss(self, conversation_service, db, session):
        """Test getting existing conversation when cache misses."""
        user_id = "wecom:cache_miss_user"
        platform = "wecom"
        
        # Create a conversation in database (not cached)
        conversation = ConversationRepository.create_conversation(user_id, platform)
        
        # Get or create should find it in database and cache it
        result = conversation_service.get_or_create_conversation(user_id, platform)
        
        assert result.id == conversation.id
        assert result.user_identifier == user_id
        
        # Verify it was cached
        cached_id = conversation_service.cache.get_active_conversation_id(user_id)
        assert cached_id == conversation.id
    
    def test_create_new_conversation_when_none_exists(self, conversation_service, db, session):
        """Test creating new conversation when none exists."""
        user_id = "wecom:new_user"
        platform = "wecom"
        
        # Get or create should create new conversation
        result = conversation_service.get_or_create_conversation(user_id, platform)
        
        assert result.id is not None
        assert result.user_identifier == user_id
        assert result.platform == platform
        assert result.is_active is True
        assert result.message_count == 0
        
        # Verify it was cached
        cached_id = conversation_service.cache.get_active_conversation_id(user_id)
        assert cached_id == result.id
    
    def test_cache_metadata_updated(self, conversation_service, cache_service, db, session):
        """Test that conversation metadata is cached."""
        user_id = "wecom:metadata_user"
        platform = "wecom"
        
        result = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Verify metadata was cached
        metadata = cache_service.get_conversation_metadata(result.id)
        assert metadata is not None
        assert metadata['user_identifier'] == user_id
        assert metadata['platform'] == platform
        assert metadata['message_count'] == 0


class TestAddMessage:
    """Tests for add_message method."""
    
    def test_add_message_success(self, conversation_service, db, session):
        """Test successfully adding a message."""
        # Create conversation
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add message
        message = conversation_service.add_message(
            conversation.id,
            "user",
            "Hello, this is a test"
        )
        
        assert message is not None
        assert message.conversation_id == conversation.id
        assert message.role == "user"
        assert message.content == "Hello, this is a test"
        
        # Verify message count was incremented
        session.refresh(conversation)
        assert conversation.message_count == 1
    
    def test_add_message_with_token_count(self, conversation_service, db, session):
        """Test adding message with token count."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        message = conversation_service.add_message(
            conversation.id,
            "assistant",
            "AI response",
            token_count=50
        )
        
        assert message is not None
        assert message.token_count == 50
    
    def test_add_message_cached_in_redis(self, conversation_service, cache_service, db, session):
        """Test that added message is cached in Redis."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        message = conversation_service.add_message(
            conversation.id,
            "user",
            "Test message"
        )
        
        # Verify message was cached
        cached_messages = cache_service.get_messages(conversation.id)
        assert cached_messages is not None
        assert len(cached_messages) == 1
        assert cached_messages[0]['content'] == "Test message"
        assert cached_messages[0]['role'] == "user"
    
    def test_add_multiple_messages(self, conversation_service, db, session):
        """Test adding multiple messages to a conversation."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add user message
        msg1 = conversation_service.add_message(conversation.id, "user", "Hello")
        assert msg1 is not None
        
        # Add assistant message
        msg2 = conversation_service.add_message(conversation.id, "assistant", "Hi there")
        assert msg2 is not None
        
        # Verify count
        session.refresh(conversation)
        assert conversation.message_count == 2
        
        # Verify both messages exist
        messages = MessageRepository.get_conversation_messages(conversation.id)
        assert len(messages) == 2


class TestGetContextMessages:
    """Tests for get_context_messages method."""
    
    def test_get_context_from_cache(self, conversation_service, cache_service, db, session):
        """Test getting context messages from cache."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add messages to cache
        cache_service.add_message(conversation.id, "user", "Hello", datetime.utcnow(), 1)
        cache_service.add_message(conversation.id, "assistant", "Hi", datetime.utcnow(), 2)
        
        # Get context
        messages = conversation_service.get_context_messages(conversation.id)
        
        assert len(messages) == 2
        assert messages[0]['role'] == "user"
        assert messages[1]['role'] == "assistant"
    
    def test_get_context_cache_miss_loads_from_db(self, conversation_service, db, session):
        """Test that cache miss loads messages from database."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add messages to database only
        MessageRepository.add_message(conversation.id, "user", "First")
        MessageRepository.add_message(conversation.id, "assistant", "Second")
        
        # Get context (should load from DB)
        messages = conversation_service.get_context_messages(conversation.id)
        
        assert len(messages) == 2
        assert messages[0]['content'] == "First"
        assert messages[1]['content'] == "Second"
    
    def test_get_context_caches_loaded_messages(self, conversation_service, cache_service, db, session):
        """Test that messages loaded from DB are cached."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add messages to database
        MessageRepository.add_message(conversation.id, "user", "Test")
        
        # Get context (loads from DB and caches)
        messages = conversation_service.get_context_messages(conversation.id)
        assert len(messages) == 1
        
        # Verify it was cached
        cached = cache_service.get_messages(conversation.id)
        assert cached is not None
        assert len(cached) == 1
        assert cached[0]['content'] == "Test"
    
    def test_get_context_respects_limit(self, conversation_service, db, session):
        """Test that context messages respect max_messages limit."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Add 5 messages
        for i in range(5):
            MessageRepository.add_message(conversation.id, "user", f"Message {i+1}")
        
        # Get only 3 most recent
        messages = conversation_service.get_context_messages(conversation.id, max_messages=3)
        
        assert len(messages) == 3
        assert messages[0]['content'] == "Message 3"
        assert messages[2]['content'] == "Message 5"
    
    def test_get_context_empty_conversation(self, conversation_service, db, session):
        """Test getting context from conversation with no messages."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        messages = conversation_service.get_context_messages(conversation.id)
        
        assert messages == []


class TestCreateNewConversation:
    """Tests for create_new_conversation method."""
    
    def test_create_new_conversation_ends_current(self, conversation_service, db, session):
        """Test that creating new conversation ends the current one."""
        user_id = "wecom:user"
        platform = "wecom"
        
        # Create first conversation
        conv1 = conversation_service.get_or_create_conversation(user_id, platform)
        assert conv1.is_active is True
        
        # Create new conversation
        conv2 = conversation_service.create_new_conversation(user_id, platform)
        
        # Verify new conversation is active
        assert conv2.id != conv1.id
        assert conv2.is_active is True
        
        # Verify old conversation is ended
        session.refresh(conv1)
        assert conv1.is_active is False
        assert conv1.ended_at is not None
    
    def test_create_new_conversation_when_none_exists(self, conversation_service, db, session):
        """Test creating new conversation when no active conversation exists."""
        user_id = "wecom:new_user"
        platform = "wecom"
        
        # Create new conversation (no existing one)
        conversation = conversation_service.create_new_conversation(user_id, platform)
        
        assert conversation.id is not None
        assert conversation.user_identifier == user_id
        assert conversation.is_active is True
    
    def test_create_new_conversation_updates_cache(self, conversation_service, cache_service, db, session):
        """Test that new conversation is cached."""
        user_id = "wecom:user"
        platform = "wecom"
        
        conversation = conversation_service.create_new_conversation(user_id, platform)
        
        # Verify cached
        cached_id = cache_service.get_active_conversation_id(user_id)
        assert cached_id == conversation.id
        
        # Verify metadata cached
        metadata = cache_service.get_conversation_metadata(conversation.id)
        assert metadata is not None
        assert metadata['user_identifier'] == user_id
    
    def test_create_new_conversation_clears_old_cache(self, conversation_service, cache_service, db, session):
        """Test that old conversation cache is cleared."""
        user_id = "wecom:user"
        platform = "wecom"
        
        # Create first conversation
        conv1 = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Add some messages to cache
        cache_service.add_message(conv1.id, "user", "Test", datetime.utcnow())
        
        # Create new conversation
        conv2 = conversation_service.create_new_conversation(user_id, platform)
        
        # Verify old conversation cache is cleared
        old_messages = cache_service.get_messages(conv1.id)
        assert old_messages is None
        
        # Verify new conversation is cached
        new_cached_id = cache_service.get_active_conversation_id(user_id)
        assert new_cached_id == conv2.id


class TestGetConversationSummary:
    """Tests for get_conversation_summary method."""
    
    def test_get_summary_with_messages(self, conversation_service, db, session):
        """Test getting summary of conversation with messages."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        MessageRepository.add_message(conversation.id, "user", "First message")
        MessageRepository.add_message(conversation.id, "assistant", "Second message")
        ConversationRepository.increment_message_count(conversation.id)
        ConversationRepository.increment_message_count(conversation.id)
        
        summary = conversation_service.get_conversation_summary(conversation.id)
        
        assert summary is not None
        assert summary['id'] == conversation.id
        assert summary['message_count'] == 2
        assert summary['last_message'] is not None
        assert summary['last_message']['content'] == "Second message"
        assert summary['is_active'] is True
    
    def test_get_summary_empty_conversation(self, conversation_service, db, session):
        """Test getting summary of conversation with no messages."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        summary = conversation_service.get_conversation_summary(conversation.id)
        
        assert summary is not None
        assert summary['message_count'] == 0
        assert summary['last_message'] is None
    
    def test_get_summary_nonexistent_conversation(self, conversation_service, db, session):
        """Test getting summary of non-existent conversation."""
        summary = conversation_service.get_conversation_summary(99999)
        assert summary is None
    
    def test_get_summary_truncates_long_message(self, conversation_service, db, session):
        """Test that summary truncates long last message."""
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        long_content = "A" * 200  # 200 characters
        MessageRepository.add_message(conversation.id, "user", long_content)
        
        summary = conversation_service.get_conversation_summary(conversation.id)
        
        assert summary is not None
        assert len(summary['last_message']['content']) == 100  # Truncated


class TestGetUserHistory:
    """Tests for get_user_history method."""
    
    def test_get_user_history(self, conversation_service, db, session):
        """Test getting user's conversation history."""
        user_id = "wecom:history_user"
        
        # Create multiple conversations
        conv1 = ConversationRepository.create_conversation(user_id, "wecom")
        MessageRepository.add_message(conv1.id, "user", "First conv")
        ConversationRepository.increment_message_count(conv1.id)
        
        conv2 = ConversationRepository.create_conversation(user_id, "wecom")
        MessageRepository.add_message(conv2.id, "user", "Second conv")
        ConversationRepository.increment_message_count(conv2.id)
        
        # Get history
        history = conversation_service.get_user_history(user_id)
        
        assert len(history) == 2
        # Should be ordered by most recent first
        assert history[0]['id'] == conv2.id
        assert history[1]['id'] == conv1.id
    
    def test_get_user_history_respects_limit(self, conversation_service, db, session):
        """Test that history respects limit parameter."""
        user_id = "wecom:limit_user"
        
        # Create 5 conversations
        for i in range(5):
            ConversationRepository.create_conversation(user_id, "wecom")
        
        # Get history with limit
        history = conversation_service.get_user_history(user_id, limit=3)
        
        assert len(history) == 3
    
    def test_get_user_history_empty(self, conversation_service, db, session):
        """Test getting history for user with no conversations."""
        history = conversation_service.get_user_history("wecom:no_history")
        assert history == []


class TestErrorHandling:
    """Tests for error handling and degradation."""
    
    def test_add_message_with_redis_unavailable(self, db, session):
        """Test adding message when Redis is unavailable."""
        # Create service with None redis
        service = ConversationService(cache_service=CacheService(redis_client=None))
        
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        
        # Should still work with database only
        message = service.add_message(conversation.id, "user", "Test")
        
        assert message is not None
        assert message.content == "Test"
    
    def test_get_context_with_redis_unavailable(self, db, session):
        """Test getting context when Redis is unavailable."""
        service = ConversationService(cache_service=CacheService(redis_client=None))
        
        conversation = ConversationRepository.create_conversation("wecom:user", "wecom")
        MessageRepository.add_message(conversation.id, "user", "Test")
        
        # Should load from database
        messages = service.get_context_messages(conversation.id)
        
        assert len(messages) == 1
        assert messages[0]['content'] == "Test"
