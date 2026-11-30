"""
Unit tests for health check endpoint.
Tests normal status, Redis failure, and database failure scenarios.
Requirements: 6.1, 6.2, 6.3
"""
import pytest
from unittest.mock import patch
from flask import Flask
from app.routes.status import status_bp
from app.extensions import db


@pytest.fixture
def test_app():
    """Create a test Flask application."""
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
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(test_app):
    """Create a test client."""
    return test_app.test_client()


class TestHealthEndpoint:
    """Tests for the /health endpoint."""
    
    def test_health_check_normal_status(self, client):
        """
        Test health check returns ok status when all systems are operational.
        Requirements: 6.1
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            # Mock Redis as available and working
            mock_redis.ping.return_value = True
            
            with patch('app.routes.status.ConversationRepository.get_active_conversation_count') as mock_count:
                mock_count.return_value = 5
                
                response = client.get('/health')
                
                assert response.status_code == 200
                data = response.get_json()
                
                assert data['status'] == 'ok'
                assert data['redis']['status'] == 'ok'
                assert data['database']['status'] == 'ok'
                assert data['active_conversations'] == 5
                assert 'timestamp' in data
    
    def test_health_check_redis_unavailable(self, client):
        """
        Test health check when Redis client is not initialized.
        Requirements: 6.2
        """
        with patch('app.routes.status.redis_client', None):
            with patch('app.routes.status.ConversationRepository.get_active_conversation_count') as mock_count:
                mock_count.return_value = 3
                
                response = client.get('/health')
                
                assert response.status_code == 200
                data = response.get_json()
                
                assert data['status'] == 'degraded'
                assert data['redis']['status'] == 'unavailable'
                assert data['redis']['error'] == 'Redis client not initialized'
                assert data['database']['status'] == 'ok'
                assert data['active_conversations'] == 3
    
    def test_health_check_redis_connection_error(self, client):
        """
        Test health check when Redis connection fails.
        Requirements: 6.2
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            # Mock Redis ping to raise exception
            mock_redis.ping.side_effect = Exception("Connection refused")
            
            with patch('app.routes.status.ConversationRepository.get_active_conversation_count') as mock_count:
                mock_count.return_value = 2
                
                response = client.get('/health')
                
                assert response.status_code == 200
                data = response.get_json()
                
                assert data['status'] == 'degraded'
                assert data['redis']['status'] == 'error'
                assert 'Connection refused' in data['redis']['error']
                assert data['database']['status'] == 'ok'
                assert data['active_conversations'] == 2
    
    def test_health_check_database_failure(self, client):
        """
        Test health check when database connection fails.
        Requirements: 6.3
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            mock_redis.ping.return_value = True
            
            with patch('app.routes.status.db.session.execute') as mock_execute:
                # Mock database query to raise exception
                mock_execute.side_effect = Exception("Database connection lost")
                
                response = client.get('/health')
                
                assert response.status_code == 503
                data = response.get_json()
                
                assert data['status'] == 'error'
                assert data['redis']['status'] == 'ok'
                assert data['database']['status'] == 'error'
                assert 'Database connection lost' in data['database']['error']
                # Active conversations should be 0 or None when DB fails
                assert data['active_conversations'] in [0, None]
    
    def test_health_check_both_systems_failing(self, client):
        """
        Test health check when both Redis and database fail.
        Requirements: 6.2, 6.3
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            mock_redis.ping.side_effect = Exception("Redis error")
            
            with patch('app.routes.status.db.session.execute') as mock_execute:
                mock_execute.side_effect = Exception("Database error")
                
                response = client.get('/health')
                
                assert response.status_code == 503
                data = response.get_json()
                
                assert data['status'] == 'error'
                assert data['redis']['status'] == 'error'
                assert data['database']['status'] == 'error'
    
    def test_health_check_active_conversation_count_error(self, client):
        """
        Test health check when getting active conversation count fails.
        Requirements: 6.1
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            mock_redis.ping.return_value = True
            
            with patch('app.routes.status.ConversationRepository.get_active_conversation_count') as mock_count:
                # Mock count query to raise exception
                mock_count.side_effect = Exception("Query failed")
                
                response = client.get('/health')
                
                # Should still return 200 since database connection itself is ok
                assert response.status_code == 200
                data = response.get_json()
                
                assert data['status'] == 'ok'
                assert data['redis']['status'] == 'ok'
                assert data['database']['status'] == 'ok'
                # Count should be None when query fails
                assert data['active_conversations'] is None
    
    def test_health_check_includes_timestamp(self, client):
        """
        Test that health check includes a timestamp.
        Requirements: 6.1
        """
        with patch('app.routes.status.redis_client') as mock_redis:
            mock_redis.ping.return_value = True
            
            with patch('app.routes.status.ConversationRepository.get_active_conversation_count') as mock_count:
                mock_count.return_value = 0
                
                response = client.get('/health')
                data = response.get_json()
                
                assert 'timestamp' in data
                assert isinstance(data['timestamp'], (int, float))
                assert data['timestamp'] > 0


class TestLegacyStatusEndpoint:
    """Tests for the legacy /status endpoint."""
    
    def test_legacy_status_endpoint(self, client):
        """Test that legacy status endpoint still works with unified response format."""
        response = client.get('/status')
        
        assert response.status_code == 200
        data = response.get_json()
        # After API standardization, response follows unified format
        assert data['ok'] is True
        assert 'data' in data
        assert data['data']['status'] == 'ok'
