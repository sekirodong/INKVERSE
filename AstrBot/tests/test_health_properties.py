"""
Property-based tests for health check and monitoring system.
Tests Redis failure fallback, database failure handling, and partial storage failure.
"""
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import patch, MagicMock
from flask import Flask
from app.routes.status import status_bp
from app.extensions import db
from app.services.conversation_service import ConversationService
from app.services.cache_service import CacheService
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository


def setup_test_app():
    """Create and setup a test Flask application."""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    
    # Register blueprint
    app.register_blueprint(status_bp)
    
    with app.app_context():
        db.create_all()
    
    return app


def cleanup_test_app(app):
    """Cleanup test application."""
    with app.app_context():
        db.session.remove()
        db.drop_all()


# Generators for property tests
user_identifiers = st.one_of(
    st.builds(lambda x: f"wecom:{x}", st.text(min_size=1, max_size=32, alphabet=st.characters(blacklist_characters=[':'], codec='utf-8'))),
    st.builds(lambda x: f"wechat_mp:{x}", st.text(min_size=1, max_size=32, alphabet=st.characters(blacklist_characters=[':'], codec='utf-8')))
)

platforms = st.sampled_from(["wecom", "wechat_mp", "public"])

message_contents = st.text(min_size=1, max_size=500)

message_roles = st.sampled_from(["user", "assistant"])


class TestRedisFailureFallback:
    """
    Property 19: Redis failure enables database fallback
    Validates: Requirements 6.2
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        user_identifier=user_identifiers,
        platform=platforms,
        content=message_contents
    )
    def test_redis_failure_enables_database_fallback(self, user_identifier, platform, content):
        """
        Feature: conversation-memory, Property 19: Redis failure enables database fallback
        Validates: Requirements 6.2
        
        For any operation when Redis is unavailable, the system should successfully 
        complete the operation using only PostgreSQL.
        """
        app = setup_test_app()
        
        try:
            with app.app_context():
                # Create service with None redis_client (simulating Redis unavailable)
                cache_service = CacheService(redis_client=None)
                service = ConversationService(cache_service=cache_service)
                
                # Operation 1: Get or create conversation should work without Redis
                conversation = service.get_or_create_conversation(user_identifier, platform)
                assert conversation is not None
                assert conversation.user_identifier == user_identifier
                assert conversation.platform == platform
                assert conversation.is_active is True
                
                # Operation 2: Add message should work without Redis
                message = service.add_message(conversation.id, "user", content)
                assert message is not None
                assert message.content == content
                assert message.role == "user"
                
                # Operation 3: Get context messages should work without Redis
                context = service.get_context_messages(conversation.id, max_messages=10)
                assert context is not None
                assert len(context) == 1
                assert context[0]['content'] == content
                
                # Verify data is in database
                db_conversation = ConversationRepository.get_by_id(conversation.id)
                assert db_conversation is not None
                assert db_conversation.message_count == 1
                
                db_messages = MessageRepository.get_conversation_messages(conversation.id)
                assert len(db_messages) == 1
                assert db_messages[0].content == content
        finally:
            cleanup_test_app(app)


class TestDatabaseFailureHandling:
    """
    Property 20: Database failure returns error
    Validates: Requirements 6.3
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        user_identifier=user_identifiers,
        platform=platforms
    )
    def test_database_failure_returns_error(self, user_identifier, platform):
        """
        Feature: conversation-memory, Property 20: Database failure returns error
        Validates: Requirements 6.3
        
        For any operation when PostgreSQL is unavailable, the system should 
        return an appropriate error response.
        """
        app = setup_test_app()
        
        try:
            with app.app_context():
                cache_service = CacheService(redis_client=None)
                service = ConversationService(cache_service=cache_service)
                
                # Mock database to raise exception
                with patch('app.repositories.conversation_repository.Conversation.query') as mock_query:
                    mock_query.filter_by.side_effect = Exception("Database connection lost")
                    
                    # Operation should handle error gracefully
                    try:
                        conversation = service.get_or_create_conversation(user_identifier, platform)
                        # If it doesn't raise, it should return None or handle gracefully
                        assert conversation is None or isinstance(conversation, Exception)
                    except Exception as e:
                        # Exception is acceptable - system is reporting the error
                        assert "Database" in str(e) or "connection" in str(e).lower()
        finally:
            cleanup_test_app(app)


class TestPartialStorageFailure:
    """
    Property 21: Partial storage failure succeeds
    Validates: Requirements 6.4
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture], deadline=None)
    @given(
        user_identifier=user_identifiers,
        platform=platforms,
        content=message_contents
    )
    def test_partial_storage_failure_succeeds_redis_fails(self, user_identifier, platform, content):
        """
        Feature: conversation-memory, Property 21: Partial storage failure succeeds
        Validates: Requirements 6.4
        
        For any message save operation where Redis fails but PostgreSQL succeeds,
        the operation should succeed by saving to the available storage.
        """
        app = setup_test_app()
        
        try:
            with app.app_context():
                # Create a mock Redis that fails
                mock_redis = MagicMock()
                mock_redis.get.side_effect = Exception("Redis error")
                mock_redis.set.side_effect = Exception("Redis error")
                mock_redis.lpush.side_effect = Exception("Redis error")
                mock_redis.lrange.side_effect = Exception("Redis error")
                mock_redis.hset.side_effect = Exception("Redis error")
                mock_redis.hgetall.side_effect = Exception("Redis error")
                mock_redis.delete.side_effect = Exception("Redis error")
                mock_redis.expire.side_effect = Exception("Redis error")
                
                cache_service = CacheService(redis_client=mock_redis)
                service = ConversationService(cache_service=cache_service)
                
                # Create conversation - should succeed even if Redis fails
                conversation = service.get_or_create_conversation(user_identifier, platform)
                assert conversation is not None
                assert conversation.user_identifier == user_identifier
                
                # Add message - should succeed even if Redis fails
                message = service.add_message(conversation.id, "user", content)
                assert message is not None
                assert message.content == content
                
                # Verify data is in database (the working storage)
                db_conversation = ConversationRepository.get_by_id(conversation.id)
                assert db_conversation is not None
                
                db_messages = MessageRepository.get_conversation_messages(conversation.id)
                assert len(db_messages) == 1
                assert db_messages[0].content == content
        finally:
            cleanup_test_app(app)
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture], deadline=None)
    @given(
        user_identifier=user_identifiers,
        platform=platforms,
        content=message_contents
    )
    def test_partial_storage_failure_succeeds_db_works_redis_works(self, user_identifier, platform, content):
        """
        Feature: conversation-memory, Property 21: Partial storage failure succeeds
        Validates: Requirements 6.4
        
        For any message save operation where both storages work,
        the operation should succeed and data should be in both places.
        """
        app = setup_test_app()
        
        try:
            with app.app_context():
                from fakeredis import FakeRedis
                fake_redis = FakeRedis(decode_responses=True)
                
                cache_service = CacheService(redis_client=fake_redis)
                service = ConversationService(cache_service=cache_service)
                
                # Create conversation - should succeed with both storages
                conversation = service.get_or_create_conversation(user_identifier, platform)
                assert conversation is not None
                
                # Add message - should succeed with both storages
                message = service.add_message(conversation.id, "user", content)
                assert message is not None
                
                # Verify data is in database
                db_messages = MessageRepository.get_conversation_messages(conversation.id)
                assert len(db_messages) == 1
                
                # Verify data is in Redis cache
                cached_messages = service.cache.get_messages(conversation.id)
                assert cached_messages is not None
                assert len(cached_messages) == 1
                assert cached_messages[0]['content'] == content
        finally:
            cleanup_test_app(app)
