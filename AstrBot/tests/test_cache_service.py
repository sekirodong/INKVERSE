"""
Unit tests for CacheService
Tests cache write/read operations and TTL management using fakeredis.
Requirements: 3.1, 3.2
"""
import pytest
from datetime import datetime
from fakeredis import FakeRedis
from app.services.cache_service import CacheService
from app.utils.cache_keys import CacheKeys


@pytest.fixture
def fake_redis():
    """Create a fake Redis client for testing."""
    return FakeRedis(decode_responses=True)


@pytest.fixture
def cache_service(fake_redis):
    """Create a CacheService instance with fake Redis."""
    return CacheService(redis_client=fake_redis, ttl=3600)


class TestActiveConversationCache:
    """Tests for active conversation caching."""
    
    def test_set_and_get_active_conversation(self, cache_service):
        """Test setting and getting active conversation ID."""
        user_id = "wecom:test_user"
        conversation_id = 123
        
        # Set active conversation
        result = cache_service.set_active_conversation_id(user_id, conversation_id)
        assert result is True
        
        # Get active conversation
        cached_id = cache_service.get_active_conversation_id(user_id)
        assert cached_id == conversation_id
    
    def test_get_nonexistent_active_conversation(self, cache_service):
        """Test getting active conversation that doesn't exist."""
        cached_id = cache_service.get_active_conversation_id("wecom:nonexistent")
        assert cached_id is None
    
    def test_delete_active_conversation(self, cache_service):
        """Test deleting active conversation cache."""
        user_id = "wecom:test_user"
        conversation_id = 123
        
        # Set and verify
        cache_service.set_active_conversation_id(user_id, conversation_id)
        assert cache_service.get_active_conversation_id(user_id) == conversation_id
        
        # Delete and verify
        result = cache_service.delete_active_conversation(user_id)
        assert result is True
        assert cache_service.get_active_conversation_id(user_id) is None


class TestConversationMetadataCache:
    """Tests for conversation metadata caching."""
    
    def test_set_and_get_metadata(self, cache_service):
        """Test setting and getting conversation metadata."""
        conversation_id = 123
        user_id = "wecom:test_user"
        platform = "wecom"
        created_at = datetime(2024, 1, 1, 12, 0, 0)
        message_count = 5
        
        # Set metadata
        result = cache_service.set_conversation_metadata(
            conversation_id, user_id, platform, created_at, message_count
        )
        assert result is True
        
        # Get metadata
        metadata = cache_service.get_conversation_metadata(conversation_id)
        assert metadata is not None
        assert metadata['user_identifier'] == user_id
        assert metadata['platform'] == platform
        assert metadata['created_at'] == created_at.isoformat()
        assert metadata['message_count'] == message_count
    
    def test_get_nonexistent_metadata(self, cache_service):
        """Test getting metadata that doesn't exist."""
        metadata = cache_service.get_conversation_metadata(999)
        assert metadata is None
    
    def test_increment_message_count(self, cache_service):
        """Test incrementing message count in metadata."""
        conversation_id = 123
        user_id = "wecom:test_user"
        platform = "wecom"
        created_at = datetime(2024, 1, 1, 12, 0, 0)
        initial_count = 5
        
        # Set initial metadata
        cache_service.set_conversation_metadata(
            conversation_id, user_id, platform, created_at, initial_count
        )
        
        # Increment count
        result = cache_service.increment_message_count(conversation_id)
        assert result is True
        
        # Verify count increased
        metadata = cache_service.get_conversation_metadata(conversation_id)
        assert metadata['message_count'] == initial_count + 1


class TestMessageCache:
    """Tests for message caching."""
    
    def test_add_and_get_messages(self, cache_service):
        """Test adding and getting messages."""
        conversation_id = 123
        
        # Add messages
        msg1_time = datetime(2024, 1, 1, 12, 0, 0)
        msg2_time = datetime(2024, 1, 1, 12, 1, 0)
        
        cache_service.add_message(conversation_id, "user", "Hello", msg1_time, 1)
        cache_service.add_message(conversation_id, "assistant", "Hi there", msg2_time, 2)
        
        # Get messages
        messages = cache_service.get_messages(conversation_id)
        assert messages is not None
        assert len(messages) == 2
        
        # Verify chronological order (oldest first)
        assert messages[0]['role'] == "user"
        assert messages[0]['content'] == "Hello"
        assert messages[1]['role'] == "assistant"
        assert messages[1]['content'] == "Hi there"
    
    def test_get_messages_with_limit(self, cache_service):
        """Test getting messages with limit."""
        conversation_id = 123
        
        # Add 5 messages
        for i in range(5):
            cache_service.add_message(
                conversation_id, 
                "user", 
                f"Message {i}", 
                datetime(2024, 1, 1, 12, i, 0),
                i
            )
        
        # Get only 3 most recent
        messages = cache_service.get_messages(conversation_id, limit=3)
        assert messages is not None
        assert len(messages) == 3
        
        # Should get messages 2, 3, 4 (most recent 3)
        assert messages[0]['content'] == "Message 2"
        assert messages[2]['content'] == "Message 4"
    
    def test_set_messages(self, cache_service):
        """Test setting complete message list."""
        conversation_id = 123
        
        messages = [
            {'role': 'user', 'content': 'Hello', 'created_at': '2024-01-01T12:00:00', 'id': 1},
            {'role': 'assistant', 'content': 'Hi', 'created_at': '2024-01-01T12:01:00', 'id': 2},
            {'role': 'user', 'content': 'How are you?', 'created_at': '2024-01-01T12:02:00', 'id': 3}
        ]
        
        # Set messages
        result = cache_service.set_messages(conversation_id, messages)
        assert result is True
        
        # Get and verify
        cached_messages = cache_service.get_messages(conversation_id)
        assert cached_messages is not None
        assert len(cached_messages) == 3
        assert cached_messages[0]['content'] == 'Hello'
        assert cached_messages[2]['content'] == 'How are you?'
    
    def test_get_nonexistent_messages(self, cache_service):
        """Test getting messages that don't exist."""
        messages = cache_service.get_messages(999)
        assert messages is None


class TestCacheAvailability:
    """Tests for cache availability handling."""
    
    def test_operations_with_none_redis(self):
        """Test that operations handle None redis client gracefully."""
        cache_service = CacheService(redis_client=None)
        
        # All operations should return False/None without crashing
        assert cache_service.get_active_conversation_id("wecom:test") is None
        assert cache_service.set_active_conversation_id("wecom:test", 123) is False
        assert cache_service.get_conversation_metadata(123) is None
        assert cache_service.set_conversation_metadata(123, "wecom:test", "wecom", datetime.now(), 0) is False
        assert cache_service.get_messages(123) is None
        assert cache_service.add_message(123, "user", "test", datetime.now()) is False


class TestTTLManagement:
    """Tests for TTL (Time-To-Live) management."""
    
    def test_active_conversation_has_ttl(self, fake_redis, cache_service):
        """Test that active conversation cache has TTL set."""
        user_id = "wecom:test_user"
        conversation_id = 123
        
        cache_service.set_active_conversation_id(user_id, conversation_id)
        
        # Check TTL is set
        key = CacheKeys.active_conversation(user_id)
        ttl = fake_redis.ttl(key)
        assert ttl > 0
        assert ttl <= 3600  # Should be <= configured TTL
    
    def test_metadata_has_ttl(self, fake_redis, cache_service):
        """Test that metadata cache has TTL set."""
        conversation_id = 123
        
        cache_service.set_conversation_metadata(
            conversation_id, "wecom:test", "wecom", datetime.now(), 0
        )
        
        # Check TTL is set
        key = CacheKeys.conversation_metadata(conversation_id)
        ttl = fake_redis.ttl(key)
        assert ttl > 0
        assert ttl <= 3600
    
    def test_messages_have_ttl(self, fake_redis, cache_service):
        """Test that message cache has TTL set."""
        conversation_id = 123
        
        cache_service.add_message(conversation_id, "user", "test", datetime.now())
        
        # Check TTL is set
        key = CacheKeys.conversation_messages(conversation_id)
        ttl = fake_redis.ttl(key)
        assert ttl > 0
        assert ttl <= 3600
    
    def test_ttl_refreshed_on_update(self, fake_redis, cache_service):
        """Test that TTL is refreshed when cache is updated."""
        conversation_id = 123
        
        # Set initial metadata
        cache_service.set_conversation_metadata(
            conversation_id, "wecom:test", "wecom", datetime.now(), 0
        )
        
        # Get initial TTL
        key = CacheKeys.conversation_metadata(conversation_id)
        initial_ttl = fake_redis.ttl(key)
        
        # Simulate time passing by setting a lower TTL
        fake_redis.expire(key, 100)
        
        # Increment message count (should refresh TTL)
        cache_service.increment_message_count(conversation_id)
        
        # TTL should be refreshed
        new_ttl = fake_redis.ttl(key)
        assert new_ttl > 100


class TestDeleteConversationCache:
    """Tests for deleting conversation cache."""
    
    def test_delete_all_conversation_data(self, cache_service):
        """Test deleting all cache entries for a conversation."""
        conversation_id = 123
        user_id = "wecom:test_user"
        
        # Set up cache data
        cache_service.set_active_conversation_id(user_id, conversation_id)
        cache_service.set_conversation_metadata(
            conversation_id, user_id, "wecom", datetime.now(), 0
        )
        cache_service.add_message(conversation_id, "user", "test", datetime.now())
        
        # Verify data exists
        assert cache_service.get_active_conversation_id(user_id) == conversation_id
        assert cache_service.get_conversation_metadata(conversation_id) is not None
        assert cache_service.get_messages(conversation_id) is not None
        
        # Delete all
        result = cache_service.delete_conversation_cache(conversation_id, user_id)
        assert result is True
        
        # Verify all deleted
        assert cache_service.get_active_conversation_id(user_id) is None
        assert cache_service.get_conversation_metadata(conversation_id) is None
        assert cache_service.get_messages(conversation_id) is None
