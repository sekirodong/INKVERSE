"""
Property-based tests for ConversationService.
Uses Hypothesis to verify correctness properties across many inputs.
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime
from fakeredis import FakeRedis

from app.services.conversation_service import ConversationService
from app.services.cache_service import CacheService
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository


# Generators for property-based testing
# Use printable ASCII to avoid UTF-8 encoding issues
safe_text = st.text(
    alphabet=st.characters(min_codepoint=32, max_codepoint=126),  # Printable ASCII
    min_size=1,
    max_size=32
)

user_identifiers = st.one_of(
    st.builds(lambda x: f"wecom:{x}", safe_text),
    st.builds(lambda x: f"wechat_mp:{x}", safe_text)
)

platforms = st.sampled_from(["wecom", "wechat_mp", "public"])

message_contents = st.text(
    alphabet=st.characters(min_codepoint=32, max_codepoint=126),  # Printable ASCII
    min_size=1,
    max_size=100  # Reduced for faster tests
)

message_roles = st.sampled_from(["user", "assistant"])


def create_conversation_service():
    """Helper function to create a ConversationService with fake Redis."""
    fake_redis = FakeRedis(decode_responses=True)
    cache_service = CacheService(redis_client=fake_redis, ttl=3600)
    return ConversationService(cache_service=cache_service)


class TestProperty1ContextRetrievalIncludesHistory:
    """
    Feature: conversation-memory, Property 1: Context retrieval includes history
    Validates: Requirements 1.1
    
    For any user with existing conversation history, when they send a new message,
    the context passed to the LLM should include their recent message history.
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        messages=st.lists(
            st.tuples(message_roles, message_contents),
            min_size=1,
            max_size=5
        )
    )
    def test_context_includes_history(self, db, session, user_id, platform, messages):
        """Test that context retrieval includes conversation history."""
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Add messages to create history
        for role, content in messages:
            conversation_service.add_message(conversation.id, role, content)
        
        # Get context
        context = conversation_service.get_context_messages(conversation.id)
        
        # Verify context includes all messages
        assert len(context) == len(messages)
        
        # Verify messages are in chronological order
        for i, (expected_role, expected_content) in enumerate(messages):
            assert context[i]['role'] == expected_role
            assert context[i]['content'] == expected_content


class TestProperty3ContextWindowRespectsLimit:
    """
    Feature: conversation-memory, Property 3: Context window respects limit
    Validates: Requirements 1.3
    
    For any conversation with more than N messages, when retrieving context messages
    with limit N, the returned list should contain exactly N most recent messages.
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        num_messages=st.integers(min_value=5, max_value=15),
        limit=st.integers(min_value=1, max_value=10)
    )
    def test_context_respects_limit(self, db, session, user_id, platform, num_messages, limit):
        """Test that context window respects the limit parameter."""
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Add more messages than the limit
        for i in range(num_messages):
            conversation_service.add_message(conversation.id, "user", f"Message {i}")
        
        # Get context with limit
        context = conversation_service.get_context_messages(conversation.id, max_messages=limit)
        
        # Verify we get exactly limit messages (or fewer if conversation has fewer)
        expected_count = min(limit, num_messages)
        assert len(context) == expected_count
        
        # Verify we got the most recent messages
        if num_messages > limit:
            # Should start from message (num_messages - limit)
            start_index = num_messages - limit
            for i, msg in enumerate(context):
                assert msg['content'] == f"Message {start_index + i}"


class TestProperty4MessagesBidirectionallyPersisted:
    """
    Feature: conversation-memory, Property 4: Messages are persisted bidirectionally
    Validates: Requirements 1.4
    
    For any user message and subsequent AI reply, both messages should be saved
    to the conversation with correct roles ("user" and "assistant").
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        user_message=message_contents,
        ai_message=message_contents
    )
    def test_bidirectional_persistence(self, db, session, user_id, platform, user_message, ai_message):
        """Test that both user and assistant messages are persisted."""
        # Clean database before each example
        from app.models import Conversation, Message
        Message.query.delete()
        Conversation.query.delete()
        db.session.commit()
        
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Add user message
        user_msg = conversation_service.add_message(conversation.id, "user", user_message)
        assert user_msg is not None
        assert user_msg.role == "user"
        assert user_msg.content == user_message
        
        # Add assistant message
        ai_msg = conversation_service.add_message(conversation.id, "assistant", ai_message)
        assert ai_msg is not None
        assert ai_msg.role == "assistant"
        assert ai_msg.content == ai_message
        
        # Verify both are persisted in database
        messages = MessageRepository.get_conversation_messages(conversation.id)
        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[0].content == user_message
        assert messages[1].role == "assistant"
        assert messages[1].content == ai_message


class TestProperty6NewConversationCommandCreatesFreshSession:
    """
    Feature: conversation-memory, Property 6: New conversation command creates fresh session
    Validates: Requirements 2.1
    
    For any user with an active conversation, when they create a new conversation,
    a new Conversation should be created and the old conversation's is_active flag
    should be set to False.
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        old_messages=st.lists(message_contents, min_size=1, max_size=3),
        new_message=message_contents
    )
    def test_new_conversation_creates_fresh_session(self, db, session, user_id, platform, old_messages, new_message):
        """Test that new conversation command creates fresh session and ends old one."""
        conversation_service = create_conversation_service()
        
        # Create first conversation with messages
        conv1 = conversation_service.get_or_create_conversation(user_id, platform)
        for content in old_messages:
            conversation_service.add_message(conv1.id, "user", content)
        
        # Create new conversation
        conv2 = conversation_service.create_new_conversation(user_id, platform)
        
        # Verify new conversation is different
        assert conv2.id != conv1.id
        assert conv2.is_active is True
        
        # Verify old conversation is ended
        session.refresh(conv1)
        assert conv1.is_active is False
        assert conv1.ended_at is not None
        
        # Add message to new conversation
        conversation_service.add_message(conv2.id, "user", new_message)
        
        # Verify new conversation has only the new message
        new_context = conversation_service.get_context_messages(conv2.id)
        assert len(new_context) == 1
        assert new_context[0]['content'] == new_message


class TestProperty7OldConversationDataPersists:
    """
    Feature: conversation-memory, Property 7: Old conversation data persists after session switch
    Validates: Requirements 2.2, 2.3
    
    For any user who creates a new conversation, the old conversation's messages
    should remain in the database and should not be included in the new conversation's context.
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        old_messages=st.lists(message_contents, min_size=1, max_size=3),
        new_messages=st.lists(message_contents, min_size=1, max_size=3)
    )
    def test_old_conversation_data_persists(self, db, session, user_id, platform, old_messages, new_messages):
        """Test that old conversation data persists after creating new conversation."""
        # Clean database before each example
        from app.models import Conversation, Message
        Message.query.delete()
        Conversation.query.delete()
        db.session.commit()
        
        conversation_service = create_conversation_service()
        
        # Create first conversation with messages
        conv1 = conversation_service.get_or_create_conversation(user_id, platform)
        for content in old_messages:
            conversation_service.add_message(conv1.id, "user", content)
        
        # Create new conversation with messages
        conv2 = conversation_service.create_new_conversation(user_id, platform)
        for content in new_messages:
            conversation_service.add_message(conv2.id, "user", content)
        
        # Verify old conversation messages still exist in database
        old_context = MessageRepository.get_conversation_messages(conv1.id)
        assert len(old_context) == len(old_messages)
        for i, msg in enumerate(old_context):
            assert msg.content == old_messages[i]
        
        # Verify new conversation only has new messages
        new_context = conversation_service.get_context_messages(conv2.id)
        assert len(new_context) == len(new_messages)
        for i, msg in enumerate(new_context):
            assert msg['content'] == new_messages[i]


class TestProperty8SessionEndUpdatesTimestamp:
    """
    Feature: conversation-memory, Property 8: Session end updates timestamp
    Validates: Requirements 2.4
    
    For any conversation that is ended, the ended_at field should be set
    to a non-null timestamp value.
    """
    
    @settings(max_examples=20, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        messages=st.lists(message_contents, min_size=0, max_size=3)
    )
    def test_session_end_updates_timestamp(self, db, session, user_id, platform, messages):
        """Test that ending a session updates the ended_at timestamp."""
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = conversation_service.get_or_create_conversation(user_id, platform)
        
        # Add some messages
        for content in messages:
            conversation_service.add_message(conversation.id, "user", content)
        
        # Verify ended_at is initially None
        assert conversation.ended_at is None
        
        # Create new conversation (which ends the old one)
        new_conversation = conversation_service.create_new_conversation(user_id, platform)
        
        # Verify old conversation has ended_at set
        session.refresh(conversation)
        assert conversation.ended_at is not None
        assert isinstance(conversation.ended_at, datetime)
        assert conversation.is_active is False
        
        # Verify new conversation is active and has no ended_at
        assert new_conversation.is_active is True
        assert new_conversation.ended_at is None



class TestProperty11HistoryCommandReturnsConversationList:
    """
    Feature: conversation-memory, Property 11: History command returns conversation list
    Validates: Requirements 4.1
    
    For any user who sends a history query command, the system should return
    a list of their conversations.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        num_conversations=st.integers(min_value=1, max_value=5)
    )
    def test_history_returns_conversation_list(self, db, session, user_id, platform, num_conversations):
        """Test that get_user_history returns a list of conversations."""
        conversation_service = create_conversation_service()
        
        # Get initial count of conversations for this user
        initial_history = conversation_service.get_user_history(user_id)
        initial_count = len(initial_history)
        
        # Create multiple conversations for the user
        created_conversations = []
        for _ in range(num_conversations):
            conv = ConversationRepository.create_conversation(user_id, platform)
            created_conversations.append(conv)
        
        # Get user history
        history = conversation_service.get_user_history(user_id)
        
        # Verify we get a list
        assert isinstance(history, list)
        
        # Verify we get all conversations (initial + newly created)
        assert len(history) == initial_count + num_conversations
        
        # Verify each item is a conversation summary
        for summary in history:
            assert 'id' in summary
            assert 'created_at' in summary
            assert 'message_count' in summary


class TestProperty12ConversationSummaryContainsRequiredFields:
    """
    Feature: conversation-memory, Property 12: Conversation summary contains required fields
    Validates: Requirements 4.2
    
    For any conversation in the history list, the summary should include
    created_at, message_count, and last_message fields.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        has_messages=st.booleans()
    )
    def test_summary_contains_required_fields(self, db, session, user_id, platform, has_messages):
        """Test that conversation summary contains all required fields."""
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = ConversationRepository.create_conversation(user_id, platform)
        
        # Optionally add a message
        if has_messages:
            MessageRepository.add_message(conversation.id, "user", "Test message")
            ConversationRepository.increment_message_count(conversation.id)
        
        # Get summary
        summary = conversation_service.get_conversation_summary(conversation.id)
        
        # Verify required fields exist
        assert summary is not None
        assert 'created_at' in summary
        assert 'message_count' in summary
        assert 'last_message' in summary
        assert 'is_active' in summary
        
        # Verify field types
        assert isinstance(summary['created_at'], str)
        assert isinstance(summary['message_count'], int)
        assert isinstance(summary['is_active'], bool)
        
        # If there are messages, last_message should not be None
        if has_messages:
            assert summary['last_message'] is not None
            assert 'role' in summary['last_message']
            assert 'content' in summary['last_message']
            assert 'created_at' in summary['last_message']
        else:
            assert summary['last_message'] is None


class TestProperty13ConversationDetailsReturnCompleteHistory:
    """
    Feature: conversation-memory, Property 13: Conversation details return complete history
    Validates: Requirements 4.3
    
    For any conversation ID, when requesting conversation details,
    all messages belonging to that conversation should be returned.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        messages=st.lists(
            st.tuples(message_roles, message_contents),
            min_size=1,
            max_size=10
        )
    )
    def test_details_return_complete_history(self, db, session, user_id, platform, messages):
        """Test that get_context_messages returns all messages when limit is high."""
        conversation_service = create_conversation_service()
        
        # Create conversation
        conversation = ConversationRepository.create_conversation(user_id, platform)
        
        # Add messages
        for role, content in messages:
            MessageRepository.add_message(conversation.id, role, content)
        
        # Get all messages (with high limit)
        all_messages = conversation_service.get_context_messages(
            conversation.id,
            max_messages=1000  # High limit to get all
        )
        
        # Verify we get all messages
        assert len(all_messages) == len(messages)
        
        # Verify content matches
        for i, (expected_role, expected_content) in enumerate(messages):
            assert all_messages[i]['role'] == expected_role
            assert all_messages[i]['content'] == expected_content


class TestProperty14HistoryListRespectsPaginationLimit:
    """
    Feature: conversation-memory, Property 14: History list respects pagination limit
    Validates: Requirements 4.4
    
    For any user with more than 10 conversations, when retrieving their
    conversation history, only the 10 most recent conversations should be returned.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=user_identifiers,
        platform=platforms,
        num_conversations=st.integers(min_value=11, max_value=20),
        limit=st.integers(min_value=1, max_value=10)
    )
    def test_history_respects_pagination_limit(self, db, session, user_id, platform, num_conversations, limit):
        """Test that get_user_history respects the limit parameter."""
        conversation_service = create_conversation_service()
        
        # Create more conversations than the limit
        for _ in range(num_conversations):
            ConversationRepository.create_conversation(user_id, platform)
        
        # Get history with limit
        history = conversation_service.get_user_history(user_id, limit=limit)
        
        # Verify we get at most 'limit' conversations
        assert len(history) <= limit
        assert len(history) == limit  # Should be exactly limit since we have more
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow], deadline=None)
    @given(
        user_id=user_identifiers,
        platform=platforms
    )
    def test_history_default_limit_is_10(self, db, session, user_id, platform):
        """Test that default limit is 10 when more conversations exist."""
        conversation_service = create_conversation_service()
        
        # Get initial count
        initial_history = conversation_service.get_user_history(user_id)
        initial_count = len(initial_history)
        
        # Create 15 conversations
        for _ in range(15):
            ConversationRepository.create_conversation(user_id, platform)
        
        # Get history without specifying limit (should default to 10)
        history = conversation_service.get_user_history(user_id)
        
        # Verify we get at most 10 conversations
        # (If initial_count was already >= 10, we still get 10)
        assert len(history) == 10
