"""
Property-Based Tests for Fortune System
Tests universal properties that should hold for all fortune operations
Requirements: 2.6, 2.7, 2.4, 2.5
"""
import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import date, timedelta
from app.models.user import User
from app.models.fortune_record import FortuneRecord
from app.models.ink_coin import InkCoin, InkCoinTransaction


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


class TestFortuneUniquenessProperty:
    """
    Feature: frontend-integration, Property 2: 每日抽签唯一性
    For any user, attempting to draw fortune twice on the same day should be rejected
    Validates: Requirements 2.6, 2.7
    """
    
    @given(
        fortune_key=st.sampled_from(['super_luck', 'good_luck', 'small_luck', 'calm_luck', 'bad_luck']),
        story_index=st.integers(min_value=0, max_value=9),
        coins=st.integers(min_value=5, max_value=25)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_daily_fortune_uniqueness(self, db, test_user, fortune_key, story_index, coins):
        """
        Property: A user can only have one fortune record per day
        
        Given: A user and a specific date
        When: Attempting to create two fortune records for the same date
        Then: The second attempt should fail with IntegrityError
        """
        # Clean up any existing records for today
        FortuneRecord.query.filter_by(user_id=test_user.id, fortune_date=date.today()).delete()
        db.session.commit()
        
        # Create first fortune record for today
        record1 = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),
            fortune_key=fortune_key,
            story_index=story_index,
            title='测试签文',
            stars=4,
            icon='☀️',
            coins_earned=coins,
            story_text='测试故事',
            yi=['测试宜'],
            ji=['测试忌']
        )
        db.session.add(record1)
        db.session.commit()
        
        # Attempt to create second fortune record for the same day
        record2 = FortuneRecord(
            user_id=test_user.id,
            fortune_date=date.today(),  # Same date
            fortune_key='super_luck',  # Different fortune
            story_index=0,
            title='另一个签文',
            stars=5,
            icon='🎏',
            coins_earned=25,
            story_text='另一个故事',
            yi=['另一个宜'],
            ji=['另一个忌']
        )
        db.session.add(record2)
        
        # Should raise IntegrityError due to unique constraint
        with pytest.raises(Exception) as exc_info:
            db.session.commit()
        
        # Verify it's an integrity error related to the unique constraint
        assert 'UNIQUE constraint failed' in str(exc_info.value) or 'IntegrityError' in str(exc_info.type)
        
        # Rollback the failed transaction
        db.session.rollback()
        
        # Verify only one record exists for today
        records = FortuneRecord.query.filter_by(
            user_id=test_user.id,
            fortune_date=date.today()
        ).all()
        assert len(records) == 1
        assert records[0].fortune_key == fortune_key


class TestFortuneRoundtripProperty:
    """
    Feature: frontend-integration, Property 1: 抽签记录往返一致性
    For any fortune draw result, saving and retrieving should return the same data
    Validates: Requirements 2.4, 2.5
    """
    
    @given(
        fortune_key=st.sampled_from(['super_luck', 'good_luck', 'small_luck', 'calm_luck', 'bad_luck']),
        story_index=st.integers(min_value=0, max_value=9),
        title=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=('Cs',))),
        stars=st.integers(min_value=1, max_value=5),
        coins=st.integers(min_value=5, max_value=25),
        story_text=st.text(min_size=1, max_size=200, alphabet=st.characters(blacklist_categories=('Cs',))),
        days_ago=st.integers(min_value=0, max_value=365)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_fortune_record_roundtrip(self, db, test_user, fortune_key, story_index, title, 
                                      stars, coins, story_text, days_ago):
        """
        Property: Fortune record data should be preserved through save and retrieve
        
        Given: A fortune draw result with specific data
        When: Saving to database and retrieving
        Then: Retrieved data should match original data exactly
        """
        # Assume valid inputs
        assume(len(title.strip()) > 0)
        assume(len(story_text.strip()) > 0)
        
        fortune_date = date.today() - timedelta(days=days_ago)
        yi_list = ['宜事项1', '宜事项2']
        ji_list = ['忌事项1', '忌事项2']
        
        # Clean up any existing record for this date
        FortuneRecord.query.filter_by(user_id=test_user.id, fortune_date=fortune_date).delete()
        db.session.commit()
        
        # Create and save fortune record
        record = FortuneRecord(
            user_id=test_user.id,
            fortune_date=fortune_date,
            fortune_key=fortune_key,
            story_index=story_index,
            title=title,
            stars=stars,
            icon='☀️',
            coins_earned=coins,
            story_text=story_text,
            yi=yi_list,
            ji=ji_list
        )
        db.session.add(record)
        db.session.commit()
        
        # Retrieve the record
        retrieved = FortuneRecord.query.filter_by(
            user_id=test_user.id,
            fortune_date=fortune_date
        ).first()
        
        # Verify roundtrip consistency
        assert retrieved is not None
        assert retrieved.user_id == test_user.id
        assert retrieved.fortune_date == fortune_date
        assert retrieved.fortune_key == fortune_key
        assert retrieved.story_index == story_index
        assert retrieved.title == title
        assert retrieved.stars == stars
        assert retrieved.coins_earned == coins
        assert retrieved.story_text == story_text
        assert retrieved.yi == yi_list
        assert retrieved.ji == ji_list
        
        # Verify to_dict() method preserves data
        record_dict = retrieved.to_dict()
        assert record_dict['date'] == fortune_date.isoformat()
        assert record_dict['title'] == title
        assert record_dict['stars'] == stars
        assert record_dict['coins_earned'] == coins
        assert record_dict['story']['text'] == story_text
        assert record_dict['story']['yi'] == yi_list
        assert record_dict['story']['ji'] == ji_list


class TestFortuneHistoryProperty:
    """
    Additional property tests for fortune history retrieval
    """
    
    @given(
        num_records=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_fortune_history_ordering(self, db, test_user, num_records):
        """
        Property: Fortune history should be ordered by date descending
        
        Given: Multiple fortune records for different dates
        When: Retrieving user's fortune history
        Then: Records should be ordered from newest to oldest
        """
        # Clean up existing records
        FortuneRecord.query.filter_by(user_id=test_user.id).delete()
        db.session.commit()
        
        # Create fortune records for different dates
        for i in range(num_records):
            record = FortuneRecord(
                user_id=test_user.id,
                fortune_date=date.today() - timedelta(days=i),
                fortune_key='good_luck',
                story_index=i,
                title=f'签文{i}',
                stars=4,
                icon='☀️',
                coins_earned=18,
                story_text=f'故事{i}',
                yi=['宜'],
                ji=['忌']
            )
            db.session.add(record)
        db.session.commit()
        
        # Retrieve history
        pagination = FortuneRecord.get_user_history(test_user.id, page=1, per_page=num_records)
        records = pagination.items
        
        # Verify ordering (newest first)
        assert len(records) == num_records
        for i in range(len(records) - 1):
            assert records[i].fortune_date >= records[i + 1].fortune_date
        
        # Verify the newest record is first
        assert records[0].fortune_date == date.today()
        
        # Verify the oldest record is last
        assert records[-1].fortune_date == date.today() - timedelta(days=num_records - 1)


class TestInkCoinTransactionProperty:
    """
    Property tests for ink coin transactions related to fortune draws
    """
    
    @given(
        initial_balance=st.integers(min_value=0, max_value=10000),
        coins_earned=st.integers(min_value=5, max_value=25)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_fortune_claim_atomicity(self, db, test_user, initial_balance, coins_earned):
        """
        Property: Claiming fortune coins should atomically update balance and create transaction
        
        Given: A user with an ink coin account
        When: Claiming fortune reward coins
        Then: Balance should increase and transaction record should be created with matching amount
        """
        # Clean up existing ink coin account and all transactions
        existing_account = InkCoin.query.filter_by(user_id=test_user.id).first()
        if existing_account:
            InkCoinTransaction.query.filter_by(account_id=existing_account.id).delete()
            db.session.delete(existing_account)
            db.session.commit()
        
        # Create fresh ink coin account
        ink_coin = InkCoin(user_id=test_user.id, balance=initial_balance)
        db.session.add(ink_coin)
        db.session.commit()
        
        # Refresh to get the ID
        db.session.refresh(ink_coin)
        
        # Add coins (simulating fortune claim)
        success = ink_coin.add_coins(coins_earned, "每日抽签奖励")
        db.session.commit()
        
        # Verify atomicity
        assert success is True
        assert ink_coin.balance == initial_balance + coins_earned
        assert ink_coin.total_earned == coins_earned
        
        # Verify transaction record
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 1
        assert transactions[0].amount == coins_earned
        assert transactions[0].transaction_type == 'earn'
        assert '抽签' in transactions[0].reason
        
        # Verify balance matches sum of transactions
        total_from_transactions = sum(t.amount for t in transactions)
        assert ink_coin.balance == initial_balance + total_from_transactions
