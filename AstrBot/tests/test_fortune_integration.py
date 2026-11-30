"""
Integration tests for Fortune System (抽签系统)
Tests the complete flow: draw → claim → view history
Validates Requirements: 2.4, 2.5, 2.9, 4.8
"""
import pytest
from datetime import date, datetime
from app.models import User, InkCoin, InkCoinTransaction, FortuneRecord
from app.extensions import db


@pytest.fixture
def test_user(db, session):
    """Create a test user with ink coin account"""
    user = User(
        username='test_fortune_user',
        email='fortune@test.com',
        uid='TEST_FORTUNE_001'
    )
    user.set_password('testpass123')
    session.add(user)
    session.commit()
    
    # Create ink coin account
    ink_coin = InkCoin(user_id=user.id, balance=0)
    session.add(ink_coin)
    session.commit()
    
    return user


class TestFortuneIntegration:
    """Integration tests for complete fortune drawing flow"""
    
    def test_complete_fortune_flow_database(self, test_user, session):
        """
        Test complete flow at database level: create fortune → claim coins → verify history
        Validates: Requirements 2.4, 2.5, 2.9, 4.8
        """
        # Step 1: Verify initial state
        ink_coin = InkCoin.query.filter_by(user_id=test_user.id).first()
        assert ink_coin.balance == 0
        
        # Step 2: Create a fortune record (simulating draw)
        fortune_record = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉星高照',
            stars=4,
            icon='☀️',
            coins_earned=18,
            story_text='今天的阳光闻起来像刚烤好的吐司',
            yi=['列To-Do List', '早起十分钟'],
            ji=['赖床不起', '拖拖拉拉']
        )
        session.add(fortune_record)
        session.commit()
        
        # Step 3: Verify fortune record was saved (Requirement 2.4)
        saved_fortune = FortuneRecord.get_today_fortune(test_user.id)
        assert saved_fortune is not None
        assert saved_fortune.title == '吉星高照'
        assert saved_fortune.stars == 4
        assert saved_fortune.coins_earned == 18
        assert saved_fortune.fortune_date == date.today()
        
        # Step 4: Claim the reward (simulating claim API)
        coins_to_claim = saved_fortune.coins_earned
        success = ink_coin.add_coins(coins_to_claim, '每日抽签奖励')
        session.commit()
        
        assert success is True
        
        # Step 5: Verify ink coin balance updated (Requirement 2.9, 4.8)
        assert ink_coin.balance == coins_to_claim
        assert ink_coin.total_earned == coins_to_claim
        
        # Step 6: Verify transaction record was created (Requirement 4.8 - atomicity)
        transaction = InkCoinTransaction.query.filter_by(
            account_id=ink_coin.id
        ).first()
        assert transaction is not None
        assert transaction.amount == coins_to_claim
        assert transaction.transaction_type == 'earn'
        assert '抽签' in transaction.reason
        
        # Step 7: Verify fortune history (Requirement 2.5)
        history = FortuneRecord.get_user_history(test_user.id, page=1, per_page=10)
        assert history.total == 1
        assert len(history.items) == 1
        assert history.items[0].title == '吉星高照'
        
        # Step 8: Verify cannot create duplicate fortune for same day
        duplicate_fortune = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='super_luck',
            story_index=1,
            title='锦鲤附体',
            stars=5,
            icon='🎏',
            coins_earned=25,
            story_text='测试',
            yi=['测试'],
            ji=['测试']
        )
        session.add(duplicate_fortune)
        
        # Should raise IntegrityError due to unique constraint
        with pytest.raises(Exception):
            session.commit()
        session.rollback()
    
    def test_ink_coin_transaction_atomicity(self, test_user, session):
        """
        Test that ink coin balance and transaction record are updated atomically
        Validates: Requirement 4.8
        """
        ink_coin = InkCoin.query.filter_by(user_id=test_user.id).first()
        
        # Simulate drawing and claiming
        coins_to_claim = 18
        
        # Add coins
        success = ink_coin.add_coins(coins_to_claim, '每日抽签奖励')
        session.commit()
        
        assert success is True
        
        # Verify atomicity: balance and transaction must match
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        
        # Sum all transactions
        total_from_transactions = sum(t.amount for t in transactions)
        
        # Balance must equal sum of all transactions
        assert ink_coin.balance == total_from_transactions
        assert ink_coin.balance == coins_to_claim
    
    def test_fortune_history_pagination(self, test_user, session):
        """
        Test fortune history pagination
        Validates: Requirement 2.5
        """
        # Create multiple fortune records for testing pagination
        for i in range(5):
            fortune = FortuneRecord(
                user_id=test_user.id,
                fortune_date=date(2025, 1, 15 + i),
                fortune_key='good',
                story_index=i,
                title=f'测试签文 {i}',
                stars=3,
                icon='🌟',
                coins_earned=10,
                story_text='测试故事',
                yi=['宜测试'],
                ji=['忌偷懒']
            )
            session.add(fortune)
        session.commit()
        
        # Test first page
        page1 = FortuneRecord.get_user_history(test_user.id, page=1, per_page=3)
        assert len(page1.items) == 3
        assert page1.total == 5
        assert page1.page == 1
        assert page1.has_next is True
        assert page1.has_prev is False
        
        # Test second page
        page2 = FortuneRecord.get_user_history(test_user.id, page=2, per_page=3)
        assert len(page2.items) == 2
        assert page2.page == 2
        assert page2.has_next is False
        assert page2.has_prev is True
    
    def test_multiple_transactions_balance_consistency(self, test_user, session):
        """
        Test that multiple transactions maintain balance consistency
        Validates: Requirement 4.8
        """
        ink_coin = InkCoin.query.filter_by(user_id=test_user.id).first()
        
        # Perform multiple operations
        operations = [
            ('add', 50, '测试充值1'),
            ('add', 30, '测试充值2'),
            ('spend', 20, '测试消费1'),
            ('add', 10, '测试充值3'),
            ('spend', 15, '测试消费2'),
        ]
        
        expected_balance = 0
        for op_type, amount, reason in operations:
            if op_type == 'add':
                ink_coin.add_coins(amount, reason)
                expected_balance += amount
            else:
                ink_coin.spend_coins(amount, reason)
                expected_balance -= amount
            session.commit()
        
        # Verify final balance
        assert ink_coin.balance == expected_balance
        assert ink_coin.balance == 55  # 50 + 30 - 20 + 10 - 15
        
        # Verify all transactions recorded
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 5
        
        # Verify transaction sum equals balance
        total_from_transactions = sum(t.amount for t in transactions)
        assert ink_coin.balance == total_from_transactions
    
    def test_fortune_record_completeness(self, test_user, session):
        """
        Test that fortune records contain all required fields
        Validates: Requirement 2.4
        """
        # Create a fortune record
        fortune_record = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key='good_luck',
            story_index=0,
            title='吉星高照',
            stars=4,
            icon='☀️',
            coins_earned=18,
            story_text='今天的阳光闻起来像刚烤好的吐司',
            yi=['列To-Do List', '早起十分钟'],
            ji=['赖床不起', '拖拖拉拉']
        )
        session.add(fortune_record)
        session.commit()
        
        # Retrieve the saved record
        saved_fortune = FortuneRecord.get_today_fortune(test_user.id)
        
        # Verify all required fields are present and valid
        assert saved_fortune.user_id == test_user.id
        assert saved_fortune.fortune_date == date.today()
        assert saved_fortune.fortune_key is not None
        assert saved_fortune.story_index >= 0
        assert saved_fortune.title is not None and len(saved_fortune.title) > 0
        assert saved_fortune.stars >= 1 and saved_fortune.stars <= 5
        assert saved_fortune.icon is not None
        assert saved_fortune.coins_earned > 0
        assert saved_fortune.story_text is not None and len(saved_fortune.story_text) > 0
        assert isinstance(saved_fortune.yi, list) and len(saved_fortune.yi) > 0
        assert isinstance(saved_fortune.ji, list) and len(saved_fortune.ji) > 0
        assert saved_fortune.created_at is not None
    
    def test_fortune_and_coin_integration(self, test_user, session):
        """
        Test the complete integration between fortune records and ink coins
        Validates: Requirements 2.4, 2.9, 4.8
        """
        ink_coin = InkCoin.query.filter_by(user_id=test_user.id).first()
        initial_balance = ink_coin.balance
        
        # Create multiple fortune records and claim rewards
        fortune_data = [
            ('super_luck', '锦鲤附体', 5, 25),
            ('good_luck', '吉星高照', 4, 18),
            ('small_luck', '小确幸', 3, 12),
        ]
        
        total_coins_earned = 0
        for i, (key, title, stars, coins) in enumerate(fortune_data):
            # Create fortune record for different days
            fortune = FortuneRecord(
                user_id=test_user.id,
                fortune_date=date(2025, 1, 20 + i),
                fortune_key=key,
                story_index=0,
                title=title,
                stars=stars,
                icon='🌟',
                coins_earned=coins,
                story_text='测试故事',
                yi=['测试宜'],
                ji=['测试忌']
            )
            session.add(fortune)
            session.commit()
            
            # Claim the reward
            ink_coin.add_coins(coins, f'{title}奖励')
            session.commit()
            
            total_coins_earned += coins
        
        # Verify final balance
        assert ink_coin.balance == initial_balance + total_coins_earned
        assert ink_coin.total_earned == total_coins_earned
        
        # Verify all fortune records exist
        history = FortuneRecord.get_user_history(test_user.id, page=1, per_page=10)
        assert history.total == 3
        
        # Verify all transactions exist
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 3
        
        # Verify transaction sum equals balance
        total_from_transactions = sum(t.amount for t in transactions)
        assert ink_coin.balance == total_from_transactions
