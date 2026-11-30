"""
Unit tests for Ink Coins API endpoints.

Tests the ink coins balance query and transaction history APIs.

Requirements: 5.2, 5.11
"""
import pytest
from unittest.mock import patch
from flask import Flask
from app.extensions import db as _db
from app.models.user import User
from app.models.ink_coin import InkCoin, InkCoinTransaction
from datetime import datetime


@pytest.fixture(scope='module')
def test_app():
    """Create and configure a test Flask application with routes."""
    _app = Flask(__name__)
    _app.config['TESTING'] = True
    _app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    _app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    _app.config['SECRET_KEY'] = 'test-secret-key'
    
    # Initialize extensions
    _db.init_app(_app)
    
    # Register blueprints
    from app.routes.metaphysics import metaphysics_bp
    from app.routes.auth import auth_bp
    
    _app.register_blueprint(metaphysics_bp)
    _app.register_blueprint(auth_bp)
    
    # Import models to register them with SQLAlchemy
    with _app.app_context():
        _db.create_all()
    
    yield _app


@pytest.fixture(scope='function')
def app(test_app):
    """Provide app context for each test."""
    ctx = test_app.app_context()
    ctx.push()
    yield test_app
    ctx.pop()


@pytest.fixture(scope='function')
def db(app):
    """Create a clean database for each test."""
    _db.session.remove()
    _db.drop_all()
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


@pytest.fixture
def client(test_app):
    """Create a test client for the Flask application."""
    return test_app.test_client()


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User(
        uid=User.generate_uid(),
        username='testuser',
        email='test@example.com',
        password_hash='hashed_password'
    )
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def authenticated_client(client, test_user, app):
    """Create an authenticated client by mocking authentication."""
    # We'll patch AuthService.verify_token to return our test user
    with patch('app.services.auth_service.AuthService.verify_token', return_value=test_user):
        # Set a dummy cookie (Flask test client uses set_cookie differently)
        client.set_cookie(key='session_token', value='test_token', domain='localhost')
        yield client


def mock_verify_token(test_user):
    """Helper to mock AuthService.verify_token."""
    return lambda token: test_user


class TestInkCoinsBalanceAPI:
    """Test ink coins balance query API."""
    
    def test_get_ink_coins_creates_account_if_not_exists(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins creates an account if it doesn't exist.
        Requirements: 5.2
        """
        # Verify no account exists initially
        assert InkCoin.query.filter_by(user_id=test_user.id).first() is None
        
        # Make request (authentication is mocked in the fixture)
        response = authenticated_client.get('/api/metaphysics/ink-coins')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['ok'] is True
        assert 'data' in data
        assert data['data']['user_id'] == test_user.id
        assert data['data']['balance'] == 0
        assert data['data']['total_earned'] == 0
        assert data['data']['total_spent'] == 0
        
        # Verify account was created in database
        ink_coin = InkCoin.query.filter_by(user_id=test_user.id).first()
        assert ink_coin is not None
        assert ink_coin.balance == 0
    
    def test_get_ink_coins_returns_existing_balance(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins returns existing balance.
        Requirements: 5.2, 2.9
        """
        # Create an ink coin account with balance
        ink_coin = InkCoin(
            user_id=test_user.id,
            balance=100,
            total_earned=150,
            total_spent=50
        )
        db.session.add(ink_coin)
        db.session.commit()
        
        # Make request (authentication is mocked in the fixture)
        response = authenticated_client.get('/api/metaphysics/ink-coins')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['ok'] is True
        assert data['data']['user_id'] == test_user.id
        assert data['data']['balance'] == 100
        assert data['data']['total_earned'] == 150
        assert data['data']['total_spent'] == 50
        assert 'updated_at' in data['data']
    
    def test_get_ink_coins_requires_authentication(self, client):
        """
        Test that GET /api/metaphysics/ink-coins requires authentication.
        Requirements: 5.10
        """
        response = client.get('/api/metaphysics/ink-coins')
        
        assert response.status_code == 401
        data = response.get_json()
        
        assert data['ok'] is False
        assert 'error' in data
        assert data['error_code'] == 'UNAUTHORIZED'


class TestInkCoinsTransactionsAPI:
    """Test ink coins transaction history API."""
    
    def test_get_transactions_empty_list_for_new_user(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins/transactions returns empty list for new user.
        Requirements: 5.2
        """
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['ok'] is True
        assert 'data' in data
        assert data['data']['transactions'] == []
        assert data['data']['pagination']['total'] == 0
        assert data['data']['pagination']['pages'] == 0
    
    def test_get_transactions_returns_transaction_list(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins/transactions returns transaction list.
        Requirements: 5.2
        """
        # Create ink coin account
        ink_coin = InkCoin(user_id=test_user.id, balance=100)
        db.session.add(ink_coin)
        db.session.flush()
        
        # Create transactions
        transactions = [
            InkCoinTransaction(
                account_id=ink_coin.id,
                amount=50,
                transaction_type='earn',
                reason='签到奖励'
            ),
            InkCoinTransaction(
                account_id=ink_coin.id,
                amount=-20,
                transaction_type='spend',
                reason='抽签消费'
            ),
            InkCoinTransaction(
                account_id=ink_coin.id,
                amount=30,
                transaction_type='earn',
                reason='任务奖励'
            )
        ]
        for t in transactions:
            db.session.add(t)
        db.session.commit()
        
        # Make request
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['ok'] is True
        assert len(data['data']['transactions']) == 3
        assert data['data']['pagination']['total'] == 3
        assert data['data']['pagination']['pages'] == 1
        
        # Verify all transactions are present (order may vary due to same timestamp)
        reasons = [t['reason'] for t in data['data']['transactions']]
        assert '签到奖励' in reasons
        assert '抽签消费' in reasons
        assert '任务奖励' in reasons
    
    def test_get_transactions_pagination(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins/transactions supports pagination.
        Requirements: 5.2
        """
        # Create ink coin account
        ink_coin = InkCoin(user_id=test_user.id, balance=100)
        db.session.add(ink_coin)
        db.session.flush()
        
        # Create 25 transactions
        for i in range(25):
            transaction = InkCoinTransaction(
                account_id=ink_coin.id,
                amount=10,
                transaction_type='earn',
                reason=f'交易{i+1}'
            )
            db.session.add(transaction)
        db.session.commit()
        
        # Request first page (default per_page=20)
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions?page=1')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['ok'] is True
        assert len(data['data']['transactions']) == 20
        assert data['data']['pagination']['page'] == 1
        assert data['data']['pagination']['total'] == 25
        assert data['data']['pagination']['pages'] == 2
        assert data['data']['pagination']['has_next'] is True
        assert data['data']['pagination']['has_prev'] is False
        
        # Request second page
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions?page=2')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert len(data['data']['transactions']) == 5
        assert data['data']['pagination']['page'] == 2
        assert data['data']['pagination']['has_next'] is False
        assert data['data']['pagination']['has_prev'] is True
    
    def test_get_transactions_custom_per_page(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins/transactions supports custom per_page.
        Requirements: 5.2
        """
        # Create ink coin account
        ink_coin = InkCoin(user_id=test_user.id, balance=100)
        db.session.add(ink_coin)
        db.session.flush()
        
        # Create 15 transactions
        for i in range(15):
            transaction = InkCoinTransaction(
                account_id=ink_coin.id,
                amount=10,
                transaction_type='earn',
                reason=f'交易{i+1}'
            )
            db.session.add(transaction)
        db.session.commit()
        
        # Request with per_page=5
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions?per_page=5')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert len(data['data']['transactions']) == 5
        assert data['data']['pagination']['per_page'] == 5
        assert data['data']['pagination']['pages'] == 3
    
    def test_get_transactions_limits_max_per_page(self, authenticated_client, test_user, db):
        """
        Test that GET /api/metaphysics/ink-coins/transactions limits max per_page to 100.
        Requirements: 5.2
        """
        # Create ink coin account
        ink_coin = InkCoin(user_id=test_user.id, balance=100)
        db.session.add(ink_coin)
        db.session.flush()
        
        # Create 10 transactions
        for i in range(10):
            transaction = InkCoinTransaction(
                account_id=ink_coin.id,
                amount=10,
                transaction_type='earn',
                reason=f'交易{i+1}'
            )
            db.session.add(transaction)
        db.session.commit()
        
        # Request with per_page=200 (should be limited to 100)
        response = authenticated_client.get('/api/metaphysics/ink-coins/transactions?per_page=200')
        
        assert response.status_code == 200
        data = response.get_json()
        
        # Should return all 10 transactions but per_page should be 100
        assert len(data['data']['transactions']) == 10
        assert data['data']['pagination']['per_page'] == 100
    
    def test_get_transactions_requires_authentication(self, client):
        """
        Test that GET /api/metaphysics/ink-coins/transactions requires authentication.
        Requirements: 5.10
        """
        response = client.get('/api/metaphysics/ink-coins/transactions')
        
        assert response.status_code == 401
        data = response.get_json()
        
        assert data['ok'] is False
        assert 'error' in data
        assert data['error_code'] == 'UNAUTHORIZED'
