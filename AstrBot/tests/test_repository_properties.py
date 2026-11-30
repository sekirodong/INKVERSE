"""
Property-based tests for Repository layer using Hypothesis.
Tests universal properties that should hold across all inputs.
Requirements: 1.2, 1.5, 3.2
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from fakeredis import FakeRedis
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository
from app.services.cache_service import CacheService


# Custom strategies for generating test data
# Use printable ASCII to avoid Unicode encoding issues
user_identifiers = st.one_of(
    st.builds(lambda x: f"wecom:{x}", st.text(min_size=1, max_size=32, alphabet=st.characters(min_codepoint=33, max_codepoint=126, blacklist_characters=[':']))),
    st.builds(lambda x: f"wechat_mp:{x}", st.text(min_size=1, max_size=32, alphabet=st.characters(min_codepoint=33, max_codepoint=126, blacklist_characters=[':']))),
    st.builds(lambda x: f"public:{x}", st.text(min_size=1, max_size=32, alphabet=st.characters(min_codepoint=33, max_codepoint=126, blacklist_characters=[':'])))
)

platforms = st.sampled_from(["wecom", "wechat_mp", "public"])

message_contents = st.text(min_size=1, max_size=100)

message_roles = st.sampled_from(["user", "assistant"])


class TestConversationCreationProperty:
    """Property-based tests for conversation creation."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(user_identifier=user_identifiers, platform=platforms)
    def test_first_message_creates_conversation(self, db, session, user_identifier, platform):
        """
        Feature: conversation-memory, Property 2: First message creates conversation
        Validates: Requirements 1.2
        
        For any new user identifier that has no existing active conversation,
        when they send their first message, a new Conversation record should be
        created and associated with that user.
        """
        # Clean up any existing conversation for this user (from previous test runs)
        existing = ConversationRepository.get_active_conversation(user_identifier)
        if existing:
            ConversationRepository.end_conversation(existing.id)
        
        # Now ensure no active conversation exists
        existing = ConversationRepository.get_active_conversation(user_identifier)
        assert existing is None, f"Expected no active conversation for {user_identifier}, but found one"
        
        # Create conversation (simulating first message)
        conversation = ConversationRepository.create_conversation(user_identifier, platform)
        
        # Verify conversation was created
        assert conversation is not None
        assert conversation.id is not None
        assert conversation.user_identifier == user_identifier
        assert conversation.platform == platform
        assert conversation.is_active is True
        assert conversation.message_count == 0
        
        # Verify it can be retrieved
        retrieved = ConversationRepository.get_active_conversation(user_identifier)
        assert retrieved is not None
        assert retrieved.id == conversation.id
        assert retrieved.user_identifier == user_identifier


class TestMessageOrderingProperty:
    """Property-based tests for message ordering."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_identifier=user_identifiers,
        platform=platforms,
        messages=st.lists(
            st.tuples(message_roles, message_contents),
            min_size=2,
            max_size=10
        )
    )
    def test_messages_are_chronologically_ordered(self, db, session, user_identifier, platform, messages):
        """
        Feature: conversation-memory, Property 5: Messages are chronologically ordered
        Validates: Requirements 1.5
        
        For any conversation, when retrieving its message history, the messages
        should be ordered by creation timestamp in ascending order.
        """
        # Create conversation
        conversation = ConversationRepository.create_conversation(user_identifier, platform)
        
        # Add messages
        added_messages = []
        for role, content in messages:
            msg = MessageRepository.add_message(conversation.id, role, content)
            added_messages.append(msg)
        
        # Retrieve messages
        retrieved_messages = MessageRepository.get_conversation_messages(conversation.id)
        
        # Verify count
        assert len(retrieved_messages) == len(messages)
        
        # Verify chronological order
        for i in range(len(retrieved_messages) - 1):
            assert retrieved_messages[i].created_at <= retrieved_messages[i + 1].created_at, \
                f"Messages not in chronological order: {retrieved_messages[i].created_at} > {retrieved_messages[i + 1].created_at}"
        
        # Verify content matches in order
        for i, (role, content) in enumerate(messages):
            assert retrieved_messages[i].role == role
            assert retrieved_messages[i].content == content


class TestCacheFallbackProperty:
    """Property-based tests for cache miss and database fallback."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        user_identifier=user_identifiers,
        platform=platforms,
        messages=st.lists(
            st.tuples(message_roles, message_contents),
            min_size=1,
            max_size=5
        )
    )
    def test_cache_miss_triggers_database_fallback(self, db, session, user_identifier, platform, messages):
        """
        Feature: conversation-memory, Property 10: Cache miss triggers database fallback
        Validates: Requirements 3.2
        
        For any conversation ID not found in Redis cache, when retrieving conversation data,
        the system should load from PostgreSQL and return valid data.
        """
        # Create a fake Redis client for testing
        fake_redis = FakeRedis(decode_responses=True)
        cache_service = CacheService(redis_client=fake_redis, ttl=3600)
        
        # Clean up any existing conversations for this user (from previous test iterations)
        existing = ConversationRepository.get_active_conversation(user_identifier)
        if existing:
            ConversationRepository.end_conversation(existing.id)
        
        # Create conversation in database
        conversation = ConversationRepository.create_conversation(user_identifier, platform)
        
        # Add messages to database
        for role, content in messages:
            msg = MessageRepository.add_message(conversation.id, role, content)
        
        # Cache the conversation data
        cache_service.set_active_conversation_id(user_identifier, conversation.id)
        cache_service.set_conversation_metadata(
            conversation.id,
            user_identifier,
            platform,
            conversation.created_at,
            len(messages)
        )
        
        # Cache messages
        for role, content in messages:
            cache_service.add_message(conversation.id, role, content, conversation.created_at)
        
        # Verify data is in cache
        cached_id = cache_service.get_active_conversation_id(user_identifier)
        assert cached_id == conversation.id
        cached_metadata = cache_service.get_conversation_metadata(conversation.id)
        assert cached_metadata is not None
        cached_messages = cache_service.get_messages(conversation.id)
        assert cached_messages is not None
        
        # Simulate cache miss by clearing Redis
        fake_redis.flushall()
        
        # Verify cache is empty
        assert cache_service.get_active_conversation_id(user_identifier) is None
        assert cache_service.get_conversation_metadata(conversation.id) is None
        assert cache_service.get_messages(conversation.id) is None
        
        # Now retrieve from database (fallback)
        db_conversation = ConversationRepository.get_active_conversation(user_identifier)
        assert db_conversation is not None
        assert db_conversation.id == conversation.id
        assert db_conversation.user_identifier == user_identifier
        assert db_conversation.platform == platform
        assert db_conversation.is_active is True
        
        # Retrieve messages from database
        db_messages = MessageRepository.get_conversation_messages(conversation.id)
        assert db_messages is not None
        assert len(db_messages) == len(messages)
        
        # Verify message content matches
        for i, (role, content) in enumerate(messages):
            assert db_messages[i].role == role
            assert db_messages[i].content == content
        
        # Verify we can repopulate cache from database
        cache_service.set_active_conversation_id(user_identifier, db_conversation.id)
        cache_service.set_conversation_metadata(
            db_conversation.id,
            db_conversation.user_identifier,
            db_conversation.platform,
            db_conversation.created_at,
            len(db_messages)
        )
        
        # Verify cache is repopulated
        repopulated_id = cache_service.get_active_conversation_id(user_identifier)
        assert repopulated_id == conversation.id
        repopulated_metadata = cache_service.get_conversation_metadata(conversation.id)
        assert repopulated_metadata is not None
        assert repopulated_metadata['user_identifier'] == user_identifier
