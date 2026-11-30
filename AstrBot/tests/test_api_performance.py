"""
API Performance Tests
Tests backend API response times according to requirements (Requirement 6.7)
"""

import pytest
import time
from flask import Flask
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.ink_coin import InkCoin
from app.models.fortune_record import FortuneRecord
from app.models.mbti_result import MBTIResult


@pytest.fixture
def app():
    """Create test app"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture
def auth_headers(client):
    """Create authenticated user and return auth headers"""
    # Register user
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'Test123!@#'
    })
    
    # Login
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'Test123!@#'
    })
    
    token = response.json['data']['access_token']
    return {'Authorization': f'Bearer {token}'}


class TestAPIPerformance:
    """Test API response times"""
    
    def test_ink_coins_balance_response_time(self, client, auth_headers):
        """Test ink coins balance API responds within 500ms (Requirement 6.7)"""
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/ink-coins',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # Convert to ms
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_checkin_status_response_time(self, client, auth_headers):
        """Test checkin status API responds within 500ms"""
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/checkin-status',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_fortune_draw_response_time(self, client, auth_headers):
        """Test fortune draw API responds within 500ms"""
        start_time = time.time()
        
        response = client.post(
            '/api/metaphysics/omikuji-draw',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code in [200, 400]  # 400 if already drawn
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_fortune_history_response_time(self, client, auth_headers):
        """Test fortune history API responds within 500ms"""
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/fortune-history?page=1&per_page=30',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_mbti_questions_response_time(self, client, auth_headers):
        """Test MBTI questions API responds within 500ms"""
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/mbti/questions',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_mbti_submit_response_time(self, client, auth_headers):
        """Test MBTI submit API responds within 500ms"""
        # Create sample answers
        answers = {str(i): 'A' if i % 2 == 0 else 'B' for i in range(1, 97)}
        
        start_time = time.time()
        
        response = client.post(
            '/api/metaphysics/mbti/submit',
            headers=auth_headers,
            json={'answers': answers}
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_mbti_result_response_time(self, client, auth_headers):
        """Test MBTI result API responds within 500ms"""
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/mbti/result',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code in [200, 404]  # 404 if no result yet
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_concurrent_requests_performance(self, client, auth_headers):
        """Test handling multiple concurrent requests efficiently"""
        import concurrent.futures
        
        def make_request(endpoint):
            start = time.time()
            response = client.get(endpoint, headers=auth_headers)
            duration = (time.time() - start) * 1000
            return response.status_code, duration
        
        endpoints = [
            '/api/metaphysics/ink-coins',
            '/api/metaphysics/checkin-status',
            '/api/metaphysics/fortune-history',
            '/api/metaphysics/mbti/result',
        ]
        
        start_time = time.time()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(make_request, ep) for ep in endpoints]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        total_time = (time.time() - start_time) * 1000
        
        # All requests should complete
        assert len(results) == 4
        
        # Total time should be less than sequential execution
        # (4 requests * 500ms = 2000ms sequential)
        assert total_time < 1500, f"Concurrent requests took {total_time}ms, expected < 1500ms"
    
    def test_large_fortune_history_response_time(self, client, auth_headers, app):
        """Test response time with large fortune history"""
        # Create many fortune records
        with app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            for i in range(100):
                record = FortuneRecord(
                    user_id=user.id,
                    fortune_date=f'2024-01-{(i % 30) + 1:02d}',
                    fortune_key='great',
                    story_index=0,
                    title='大吉',
                    stars=5,
                    icon='🌟',
                    coins_earned=100,
                    story_text='Test story',
                    yi=['Test yi'],
                    ji=['Test ji']
                )
                db.session.add(record)
            
            db.session.commit()
        
        start_time = time.time()
        
        response = client.get(
            '/api/metaphysics/fortune-history?page=1&per_page=100',
            headers=auth_headers
        )
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 200
        assert response_time < 500, f"Response time {response_time}ms exceeds 500ms limit"
    
    def test_database_query_performance(self, client, auth_headers, app):
        """Test database query performance"""
        with app.app_context():
            user = User.query.filter_by(username='testuser').first()
            
            # Test ink coin query
            start = time.time()
            ink_coin = InkCoin.query.filter_by(user_id=user.id).first()
            query_time = (time.time() - start) * 1000
            assert query_time < 50, f"Database query took {query_time}ms, expected < 50ms"
            
            # Test fortune record query
            start = time.time()
            records = FortuneRecord.query.filter_by(user_id=user.id).limit(30).all()
            query_time = (time.time() - start) * 1000
            assert query_time < 100, f"Database query took {query_time}ms, expected < 100ms"
    
    def test_error_response_performance(self, client):
        """Test error responses are fast"""
        start_time = time.time()
        
        # Request without authentication
        response = client.get('/api/metaphysics/ink-coins')
        
        end_time = time.time()
        response_time = (end_time - start_time) * 1000
        
        assert response.status_code == 401
        assert response_time < 100, f"Error response took {response_time}ms, expected < 100ms"


class TestMBTICalculationPerformance:
    """Test MBTI calculation performance"""
    
    def test_mbti_calculation_speed(self, app):
        """Test MBTI result calculation is fast"""
        from app.services.mbti_service import MBTIService
        
        with app.app_context():
            answers = {str(i): 'A' if i % 2 == 0 else 'B' for i in range(1, 97)}
            
            start_time = time.time()
            
            result = MBTIService.calculate_result(answers)
            
            end_time = time.time()
            calc_time = (end_time - start_time) * 1000
            
            assert result is not None
            assert calc_time < 100, f"MBTI calculation took {calc_time}ms, expected < 100ms"
    
    def test_dimension_analysis_speed(self, app):
        """Test dimension analysis generation is fast"""
        from app.services.mbti_service import MBTIService
        
        with app.app_context():
            dimensions = {
                'EI': {'score': 15, 'percentage': 62.5, 'tendency': 'E'},
                'SN': {'score': 18, 'percentage': 75.0, 'tendency': 'S'},
                'TF': {'score': 12, 'percentage': 50.0, 'tendency': 'T'},
                'JP': {'score': 20, 'percentage': 83.3, 'tendency': 'J'}
            }
            
            start_time = time.time()
            
            analysis = MBTIService.get_dimension_analysis(dimensions)
            
            end_time = time.time()
            analysis_time = (end_time - start_time) * 1000
            
            assert len(analysis) == 4
            assert analysis_time < 50, f"Dimension analysis took {analysis_time}ms, expected < 50ms"
