"""
Property-based tests for Ink Coins system.

Tests correctness properties using Hypothesis.

Requirements: 4.8
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.extensions import db as _db
from app.models.user import User
from app.models.ink_coin import InkCoin, InkCoinTransaction


@pytest.fixture(scope='function')
def app():
    """Create a minimal application for the tests."""
    from flask import Flask
    _app = Flask(__name__)
    _app.config['TESTING'] = True
    _app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    _app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    _db.init_app(_app)
    
    # Import models to register them with SQLAlchemy
    with _app.app_context():
        _db.create_all()
    
    ctx = _app.app_context()
    ctx.push()
    
    yield _app
    
    ctx.pop()


@pytest.fixture(scope='function')
def db(app):
    """Create a clean database for each test."""
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


class TestInkCoinTransactionAtomicity:
    """
    Property 8: 墨币交易原子性
    
    For any 墨币变动操作（增加或消费），系统应该同时更新用户余额和创建对应的交易记录，
    两者的金额应该一致
    
    Validates: Requirements 4.8
    """
    
    @given(
        amount=st.integers(min_value=1, max_value=10000),
        reason=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=('Cs',))),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_add_coins_atomicity(self, db, amount, reason, email_suffix):
        """
        Property: When adding coins, balance update and transaction record must be atomic.
        
        For any positive amount and reason:
        - The balance should increase by exactly that amount
        - A transaction record should be created with the same amount
        - The transaction type should be 'earn'
        """
        # Create a test user with unique email
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Create ink coin account
        ink_coin = InkCoin(user_id=user.id, balance=0)
        db.session.add(ink_coin)
        db.session.commit()
        
        initial_balance = ink_coin.balance
        initial_total_earned = ink_coin.total_earned
        
        # Add coins
        success = ink_coin.add_coins(amount, reason)
        db.session.commit()
        
        # Verify atomicity
        assert success is True
        
        # Balance should be updated
        assert ink_coin.balance == initial_balance + amount
        assert ink_coin.total_earned == initial_total_earned + amount
        
        # Transaction record should exist
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 1
        
        transaction = transactions[0]
        assert transaction.amount == amount
        assert transaction.transaction_type == 'earn'
        assert transaction.reason == reason
        
        # Clean up for next iteration
        db.session.delete(transaction)
        db.session.delete(ink_coin)
        db.session.delete(user)
        db.session.commit()
    
    @given(
        initial_balance=st.integers(min_value=100, max_value=10000),
        spend_amount=st.integers(min_value=1, max_value=100),
        reason=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=('Cs',))),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_spend_coins_atomicity(self, db, initial_balance, spend_amount, reason, email_suffix):
        """
        Property: When spending coins, balance update and transaction record must be atomic.
        
        For any valid spend amount (less than balance) and reason:
        - The balance should decrease by exactly that amount
        - A transaction record should be created with negative amount
        - The transaction type should be 'spend'
        """
        # Create a test user with unique email
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Create ink coin account with initial balance
        ink_coin = InkCoin(user_id=user.id, balance=initial_balance)
        db.session.add(ink_coin)
        db.session.commit()
        
        initial_total_spent = ink_coin.total_spent
        
        # Spend coins
        success = ink_coin.spend_coins(spend_amount, reason)
        db.session.commit()
        
        # Verify atomicity
        assert success is True
        
        # Balance should be updated
        assert ink_coin.balance == initial_balance - spend_amount
        assert ink_coin.total_spent == initial_total_spent + spend_amount
        
        # Transaction record should exist
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 1
        
        transaction = transactions[0]
        assert transaction.amount == -spend_amount
        assert transaction.transaction_type == 'spend'
        assert transaction.reason == reason
        
        # Clean up for next iteration
        db.session.delete(transaction)
        db.session.delete(ink_coin)
        db.session.delete(user)
        db.session.commit()
    
    @given(
        spend_amount=st.integers(min_value=101, max_value=10000),
        reason=st.text(min_size=1, max_size=50, alphabet=st.characters(blacklist_categories=('Cs',))),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_insufficient_balance_no_transaction(self, db, spend_amount, reason, email_suffix):
        """
        Property: When spending fails due to insufficient balance, no transaction record should be created.
        
        For any spend amount greater than balance:
        - The operation should fail
        - The balance should remain unchanged
        - No transaction record should be created
        """
        # Create a test user with unique email
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Create ink coin account with small balance
        initial_balance = 100
        ink_coin = InkCoin(user_id=user.id, balance=initial_balance)
        db.session.add(ink_coin)
        db.session.commit()
        
        # Try to spend more than balance
        success = ink_coin.spend_coins(spend_amount, reason)
        db.session.commit()
        
        # Verify operation failed
        assert success is False
        
        # Balance should remain unchanged
        assert ink_coin.balance == initial_balance
        
        # No transaction record should be created
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == 0
        
        # Clean up for next iteration
        db.session.delete(ink_coin)
        db.session.delete(user)
        db.session.commit()
    
    @given(
        operations=st.lists(
            st.tuples(
                st.sampled_from(['add', 'spend']),
                st.integers(min_value=1, max_value=100),
                st.text(min_size=1, max_size=20, alphabet=st.characters(blacklist_categories=('Cs',)))
            ),
            min_size=1,
            max_size=10
        ),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_multiple_operations_consistency(self, db, operations, email_suffix):
        """
        Property: After multiple operations, the sum of all transaction amounts should equal the balance change.
        
        For any sequence of add/spend operations:
        - The final balance should equal initial balance plus sum of all transaction amounts
        - The number of transaction records should equal the number of successful operations
        """
        # Create a test user with unique email
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Create ink coin account with sufficient initial balance
        initial_balance = 10000
        ink_coin = InkCoin(user_id=user.id, balance=initial_balance)
        db.session.add(ink_coin)
        db.session.commit()
        
        successful_operations = 0
        expected_balance_change = 0
        
        # Perform operations
        for op_type, amount, reason in operations:
            if op_type == 'add':
                success = ink_coin.add_coins(amount, reason)
                if success:
                    successful_operations += 1
                    expected_balance_change += amount
            else:  # spend
                success = ink_coin.spend_coins(amount, reason)
                if success:
                    successful_operations += 1
                    expected_balance_change -= amount
        
        db.session.commit()
        
        # Verify consistency
        assert ink_coin.balance == initial_balance + expected_balance_change
        
        # Number of transaction records should match successful operations
        transactions = InkCoinTransaction.query.filter_by(account_id=ink_coin.id).all()
        assert len(transactions) == successful_operations
        
        # Sum of all transaction amounts should equal balance change
        total_transaction_amount = sum(t.amount for t in transactions)
        assert total_transaction_amount == expected_balance_change
        
        # Clean up for next iteration
        for t in transactions:
            db.session.delete(t)
        db.session.delete(ink_coin)
        db.session.delete(user)
        db.session.commit()
