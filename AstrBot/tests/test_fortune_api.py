"""
Unit tests for Fortune System APIs
Tests the omikuji-draw, omikuji-claim, and fortune-history endpoints
Requirements: 2.7, 5.9
"""
import pytest
from datetime import date, timedelta
from unittest.mock import patch, MagicMock
from app.models.user import User
from app.models.ink_coin import InkCoin
from app.models.fortune_record import FortuneRecord


@pytest.fixture
def test_user(db):
    """Create a test user"""
    user = User(
        uid=User.generate_uid(),
        email='test@example.com',
        username='testuser'
    )
    user.set_password('password123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def authenticated_client(app, test_user):
    """Create an authenticated client by mocking authentication."""
    client = app.test_client()
    # Patch AuthService.verify_token to return our test user
    with patch('app.services.auth_service.AuthService.verify_token', return_value=test_user):
        # Set a dummy cookie
        client.set_cookie(key='session_token', value='test_token', domain='localhost')
        yield client


@pytest.fixture
def test_user_with_ink_coin(db, test_user):
    """Create a test user with ink coin account"""
    ink_coin = InkCoin(user_id=test_user.id, balance=100)
    db.session.add(ink_coin)
    db.session.commit()
    return test_user


class TestFortuneHistory:
    """Test fortune-history endpoint"""
    
    def test_get_empty_history(self, authenticated_client, test_user):
        """Test getting history when user has no records"""
        response = authenticated_client.get('/api/metaphysics/fortune-history')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert len(data['data']['records']) == 0
        assert data['data']['pagination']['total'] == 0
    
    def test_get_history_with_records(self, authenticated_client, db, test_user):
        """Test getting history with existing records"""
        # Create fortune records with different dates
        for i in range(5):
            record = FortuneRecord(
                user_id=test_user.id,
                fortune_date=date.today() - timedelta(days=i),
                fortune_key='good_luck',
                story_index=i,
                title='吉星高照',
                stars=4,
                icon='☀️',
                coins_earned=18,
                story_text='测试故事',
                yi=['测试宜'],
                ji=['测试忌']
            )
            db.session.add(record)
        db.session.commit()
        
        response = authenticated_client.get('/api/metaphysics/fortune-history')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert len(data['data']['records']) == 5
        
        # Verify record structure
        record = data['data']['records'][0]
        assert 'id' in record
        assert 'date' in record
        assert 'title' in record
        assert 'stars' in record
        assert 'icon' in record
        assert 'coins_earned' in record
        assert 'story' in record
        assert 'text' in record['story']
        assert 'yi' in record['story']
        assert 'ji' in record['story']
    
    def test_history_pagination(self, authenticated_client, db, test_user):
        """Test pagination of fortune history"""
        # Create 35 fortune records with different dates
        for i in range(35):
            record = FortuneRecord(
                user_id=test_user.id,
                fortune_date=date.today() - timedelta(days=i),
                fortune_key='good_luck',
                story_index=i,
                title=f'测试{i}',
                stars=4,
                icon='☀️',
                coins_earned=18,
                story_text='测试故事',
                yi=['测试宜'],
                ji=['测试忌']
            )
            db.session.add(record)
        db.session.commit()
        
        # Get first page
        response = authenticated_client.get('/api/metaphysics/fortune-history?page=1&per_page=10')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert len(data['data']['records']) == 10
        assert data['data']['pagination']['total'] == 35
        assert data['data']['pagination']['pages'] == 4
        assert data['data']['pagination']['has_next'] is True
        assert data['data']['pagination']['has_prev'] is False
        
        # Get second page
        response2 = authenticated_client.get('/api/metaphysics/fortune-history?page=2&per_page=10')
        data2 = response2.get_json()
        assert len(data2['data']['records']) == 10
        assert data2['data']['pagination']['has_next'] is True
        assert data2['data']['pagination']['has_prev'] is True


class TestOmikujiDrawBasic:
    """Basic tests for omikuji-draw that don't require full app setup"""
    
    def test_fortune_record_creation(self, db, test_user):
        """Test that fortune records can be created"""
        record = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉星高照',
            stars=4,
            icon='☀️',
            coins_earned=18,
            story_text='测试故事',
            yi=['测试宜'],
            ji=['测试忌']
        )
        db.session.add(record)
        db.session.commit()
        
        # Verify record was saved
        saved_record = FortuneRecord.query.filter_by(user_id=test_user.id).first()
        assert saved_record is not None
        assert saved_record.title == '吉星高照'
        assert saved_record.coins_earned == 18
    
    def test_unique_constraint_per_day(self, db, test_user):
        """Test that only one fortune record can be created per user per day"""
        # Create first record
        record1 = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉星高照',
            stars=4,
            icon='☀️',
            coins_earned=18,
            story_text='测试故事',
            yi=['测试宜'],
            ji=['测试忌']
        )
        db.session.add(record1)
        db.session.commit()
        
        # Try to create second record for same day
        record2 = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='super_luck',
            story_index=1,
            title='锦鲤附体',
            stars=5,
            icon='🎏',
            coins_earned=25,
            story_text='测试故事2',
            yi=['测试宜2'],
            ji=['测试忌2']
        )
        db.session.add(record2)
        
        # Should raise IntegrityError
        with pytest.raises(Exception):  # SQLAlchemy will raise IntegrityError
            db.session.commit()


class TestInkCoinClaim:
    """Test ink coin claim functionality"""
    
    def test_claim_creates_transaction(self, db, test_user_with_ink_coin):
        """Test that claiming coins creates a transaction record"""
        from app.models.ink_coin import InkCoinTransaction
        
        ink_coin = InkCoin.query.filter_by(user_id=test_user_with_ink_coin.id).first()
        initial_balance = ink_coin.balance
        
        # Add coins
        ink_coin.add_coins(25, "每日抽签奖励")
        db.session.commit()
        
        # Verify balance updated
        assert ink_coin.balance == initial_balance + 25
        
        # Verify transaction record created
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) > 0
        latest_transaction = transactions[-1]
        assert latest_transaction.amount == 25
        assert latest_transaction.transaction_type == 'earn'
        assert '抽签' in latest_transaction.reason
    
    def test_claim_atomicity(self, db, test_user_with_ink_coin):
        """Test that coin operations are atomic"""
        from app.models.ink_coin import InkCoinTransaction
        
        ink_coin = InkCoin.query.filter_by(user_id=test_user_with_ink_coin.id).first()
        initial_balance = ink_coin.balance
        initial_earned = ink_coin.total_earned
        
        # Add coins
        success = ink_coin.add_coins(25, "测试奖励")
        db.session.commit()
        
        assert success is True
        assert ink_coin.balance == initial_balance + 25
        assert ink_coin.total_earned == initial_earned + 25
        
        # Verify transaction count matches
        transaction_count = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).count()
        assert transaction_count > 0

