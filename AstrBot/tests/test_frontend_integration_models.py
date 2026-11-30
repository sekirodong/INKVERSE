"""
Unit tests for Frontend Integration models (InkCoin, FortuneRecord, MBTIResult).
Tests model creation, CRUD operations, constraints, and relationships.
Requirements: 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9
"""
from datetime import datetime, date, timedelta
import pytest
from app.models.user import User
from app.models.ink_coin import InkCoin, InkCoinTransaction
from app.models.fortune_record import FortuneRecord
from app.models.mbti_result import MBTIResult


class TestInkCoinModel:
    """Test InkCoin model creation and operations."""
    
    def test_create_ink_coin_account(self, db, session):
        """Test creating an ink coin account with default values."""
        # Create a user first
        user = User(
            uid=User.generate_uid(),
            email='test@example.com',
            username='testuser'
        )
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        # Create ink coin account
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        assert account.id is not None
        assert account.user_id == user.id
        assert account.balance == 0
        assert account.total_earned == 0
        assert account.total_spent == 0
        assert account.created_at is not None
        assert account.updated_at is not None
    
    def test_add_coins_success(self, db, session):
        """Test adding coins to an account."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        # Add coins
        result = account.add_coins(50, "每日签到")
        session.commit()
        
        assert result is True
        assert account.balance == 50
        assert account.total_earned == 50
        assert account.total_spent == 0
        
        # Verify transaction record was created
        transactions = InkCoinTransaction.query.filter_by(account_id=account.id).all()
        assert len(transactions) == 1
        assert transactions[0].amount == 50
        assert transactions[0].transaction_type == 'earn'
        assert transactions[0].reason == "每日签到"
    
    def test_add_coins_invalid_amount(self, db, session):
        """Test that adding zero or negative coins fails."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        # Try to add zero coins
        result = account.add_coins(0, "test")
        assert result is False
        assert account.balance == 0
        
        # Try to add negative coins
        result = account.add_coins(-10, "test")
        assert result is False
        assert account.balance == 0
    
    def test_spend_coins_success(self, db, session):
        """Test spending coins from an account."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id, balance=100, total_earned=100)
        session.add(account)
        session.commit()
        
        # Spend coins
        result = account.spend_coins(30, "MBTI测试")
        session.commit()
        
        assert result is True
        assert account.balance == 70
        assert account.total_spent == 30
        
        # Verify transaction record
        transactions = InkCoinTransaction.query.filter_by(
            account_id=account.id,
            transaction_type='spend'
        ).all()
        assert len(transactions) == 1
        assert transactions[0].amount == -30
        assert transactions[0].reason == "MBTI测试"
    
    def test_spend_coins_insufficient_balance(self, db, session):
        """Test that spending more than balance fails."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id, balance=20)
        session.add(account)
        session.commit()
        
        # Try to spend more than balance
        result = account.spend_coins(50, "test")
        assert result is False
        assert account.balance == 20
    
    def test_ink_coin_user_relationship(self, db, session):
        """Test the relationship between InkCoin and User."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        # Test relationship
        assert account.user.id == user.id
        assert user.ink_coin.id == account.id
    
    def test_ink_coin_to_dict(self, db, session):
        """Test converting InkCoin to dictionary."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id, balance=100, total_earned=150, total_spent=50)
        session.add(account)
        session.commit()
        
        data = account.to_dict()
        assert data['user_id'] == user.id
        assert data['balance'] == 100
        assert data['total_earned'] == 150
        assert data['total_spent'] == 50
        assert 'updated_at' in data


class TestInkCoinTransactionModel:
    """Test InkCoinTransaction model."""
    
    def test_create_transaction(self, db, session):
        """Test creating a transaction record."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        transaction = InkCoinTransaction(
            account_id=account.id,
            amount=25,
            transaction_type='earn',
            reason='抽签奖励'
        )
        session.add(transaction)
        session.commit()
        
        assert transaction.id is not None
        assert transaction.account_id == account.id
        assert transaction.amount == 25
        assert transaction.transaction_type == 'earn'
        assert transaction.reason == '抽签奖励'
        assert transaction.created_at is not None
    
    def test_transaction_to_dict(self, db, session):
        """Test converting transaction to dictionary."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        account = InkCoin(user_id=user.id)
        session.add(account)
        session.commit()
        
        transaction = InkCoinTransaction(
            account_id=account.id,
            amount=-10,
            transaction_type='spend',
            reason='消费测试'
        )
        session.add(transaction)
        session.commit()
        
        data = transaction.to_dict()
        assert data['amount'] == -10
        assert data['type'] == 'spend'
        assert data['reason'] == '消费测试'
        assert 'created_at' in data


class TestFortuneRecordModel:
    """Test FortuneRecord model creation and operations."""
    
    def test_create_fortune_record(self, db, session):
        """Test creating a fortune record."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        record = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key='super_luck',
            story_index=0,
            title='锦鲤附体',
            stars=5,
            icon='🎏',
            coins_earned=25,
            story_text='今天运气爆棚！',
            yi=['买彩票', '表白'],
            ji=['熬夜', '生气']
        )
        session.add(record)
        session.commit()
        
        assert record.id is not None
        assert record.user_id == user.id
        assert record.fortune_date == date.today()
        assert record.title == '锦鲤附体'
        assert record.stars == 5
        assert record.coins_earned == 25
        assert len(record.yi) == 2
        assert len(record.ji) == 2
    
    def test_fortune_record_unique_constraint(self, db, session):
        """Test that a user can only have one fortune record per day."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        # Create first record
        record1 = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉',
            stars=4,
            icon='✨',
            coins_earned=20,
            story_text='今天不错',
            yi=['工作'],
            ji=['争吵']
        )
        session.add(record1)
        session.commit()
        
        # Try to create second record for same user and date
        record2 = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key='bad_luck',
            story_index=0,
            title='凶',
            stars=1,
            icon='💀',
            coins_earned=5,
            story_text='今天倒霉',
            yi=[],
            ji=['出门']
        )
        session.add(record2)
        
        # Should raise IntegrityError
        with pytest.raises(Exception):
            session.commit()
    
    def test_get_today_fortune(self, db, session):
        """Test getting today's fortune record."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        # Create today's record
        record = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉',
            stars=4,
            icon='✨',
            coins_earned=20,
            story_text='今天不错',
            yi=['工作'],
            ji=['争吵']
        )
        session.add(record)
        session.commit()
        
        # Get today's fortune
        today_fortune = FortuneRecord.get_today_fortune(user.id)
        assert today_fortune is not None
        assert today_fortune.id == record.id
        assert today_fortune.fortune_date == date.today()
    
    def test_get_user_history(self, db, session):
        """Test getting user's fortune history."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        # Create multiple records
        for i in range(5):
            record = FortuneRecord(
                user_id=user.id,
                fortune_date=date.today() - timedelta(days=i),
                fortune_key='good_luck',
                story_index=i,
                title=f'签{i}',
                stars=3,
                icon='✨',
                coins_earned=15,
                story_text=f'第{i}天',
                yi=['工作'],
                ji=['争吵']
            )
            session.add(record)
        session.commit()
        
        # Get history
        pagination = FortuneRecord.get_user_history(user.id, page=1, per_page=3)
        assert pagination.total == 5
        assert len(pagination.items) == 3
        # Should be ordered by date descending
        assert pagination.items[0].fortune_date > pagination.items[1].fortune_date
    
    def test_fortune_record_to_dict(self, db, session):
        """Test converting fortune record to dictionary."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        record = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key='super_luck',
            story_index=0,
            title='锦鲤附体',
            stars=5,
            icon='🎏',
            coins_earned=25,
            story_text='今天运气爆棚！',
            yi=['买彩票', '表白'],
            ji=['熬夜', '生气']
        )
        session.add(record)
        session.commit()
        
        data = record.to_dict()
        assert data['title'] == '锦鲤附体'
        assert data['stars'] == 5
        assert data['coins_earned'] == 25
        assert 'story' in data
        assert data['story']['text'] == '今天运气爆棚！'
        assert len(data['story']['yi']) == 2
        assert len(data['story']['ji']) == 2


class TestMBTIResultModel:
    """Test MBTIResult model creation and operations."""
    
    def test_create_mbti_result(self, db, session):
        """Test creating an MBTI result."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        answers = {str(i): 'A' if i % 2 == 0 else 'B' for i in range(1, 97)}
        
        result = MBTIResult(
            user_id=user.id,
            personality_type='INTJ',
            ei_score=18,
            sn_score=20,
            tf_score=16,
            jp_score=19,
            ei_percentage=75,
            sn_percentage=83,
            tf_percentage=67,
            jp_percentage=79,
            answers=answers
        )
        session.add(result)
        session.commit()
        
        assert result.id is not None
        assert result.user_id == user.id
        assert result.personality_type == 'INTJ'
        assert result.ei_score == 18
        assert result.ei_percentage == 75
        assert len(result.answers) == 96
    
    def test_get_latest_result(self, db, session):
        """Test getting user's latest MBTI result."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        answers = {str(i): 'A' for i in range(1, 97)}
        
        # Create first result
        result1 = MBTIResult(
            user_id=user.id,
            personality_type='INTJ',
            ei_score=18, sn_score=20, tf_score=16, jp_score=19,
            ei_percentage=75, sn_percentage=83, tf_percentage=67, jp_percentage=79,
            answers=answers
        )
        session.add(result1)
        session.commit()
        
        # Create second result (newer)
        import time
        time.sleep(0.01)
        result2 = MBTIResult(
            user_id=user.id,
            personality_type='ENFP',
            ei_score=6, sn_score=4, tf_score=8, jp_score=5,
            ei_percentage=25, sn_percentage=17, tf_percentage=33, jp_percentage=21,
            answers=answers
        )
        session.add(result2)
        session.commit()
        
        # Get latest result
        latest = MBTIResult.get_latest_result(user.id)
        assert latest is not None
        assert latest.id == result2.id
        assert latest.personality_type == 'ENFP'
    
    def test_mbti_result_to_dict(self, db, session):
        """Test converting MBTI result to dictionary."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        answers = {str(i): 'A' for i in range(1, 97)}
        
        result = MBTIResult(
            user_id=user.id,
            personality_type='INTJ',
            ei_score=18, sn_score=20, tf_score=16, jp_score=19,
            ei_percentage=75, sn_percentage=83, tf_percentage=67, jp_percentage=79,
            answers=answers
        )
        session.add(result)
        session.commit()
        
        data = result.to_dict()
        assert data['personality_type'] == 'INTJ'
        assert 'dimensions' in data
        assert data['dimensions']['EI']['score'] == 18
        assert data['dimensions']['EI']['percentage'] == 75
        assert data['dimensions']['EI']['tendency'] == 'E'  # 75% means E tendency
        assert data['dimensions']['SN']['tendency'] == 'S'  # 83% means S tendency
        assert 'created_at' in data
        assert 'updated_at' in data
    
    def test_mbti_result_user_relationship(self, db, session):
        """Test the relationship between MBTIResult and User."""
        user = User(uid=User.generate_uid(), email='test@example.com', username='testuser')
        user.set_password('password123')
        session.add(user)
        session.commit()
        
        answers = {str(i): 'A' for i in range(1, 97)}
        
        result = MBTIResult(
            user_id=user.id,
            personality_type='INTJ',
            ei_score=18, sn_score=20, tf_score=16, jp_score=19,
            ei_percentage=75, sn_percentage=83, tf_percentage=67, jp_percentage=79,
            answers=answers
        )
        session.add(result)
        session.commit()
        
        # Test relationship
        assert result.user.id == user.id
        assert user.mbti_results.count() == 1
        assert user.mbti_results.first().id == result.id
