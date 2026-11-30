"""
Unit tests for account lockout mechanism.

Tests the login failure lockout functionality that locks accounts
after 5 consecutive failed login attempts for 15 minutes.

Requirements: 1.6
"""

import pytest
import time
from app.admin.models.admin_user import AdminUser
from app.admin.services.admin_auth_service import AdminAuthService
from app.extensions import db, redis_client


class TestAccountLockout:
    """
    Unit tests for account lockout after 5 failed login attempts.
    
    Tests:
    - 5 consecutive failed attempts trigger lockout
    - Locked account cannot login even with correct password
    - Account unlocks after 15 minutes
    """
    
    @pytest.fixture(autouse=True)
    def setup_test_user(self, app):
        """Create a test user for each test."""
        with app.app_context():
            # Clean up any existing test user
            existing_user = AdminUser.query.filter_by(username='lockout_test_user').first()
            if existing_user:
                db.session.delete(existing_user)
                db.session.commit()
            
            # Create test user
            user = AdminUser(
                username='lockout_test_user',
                email='lockout@test.com',
                is_active=True
            )
            user.set_password('correct_password')
            db.session.add(user)
            db.session.commit()
            
            # Clean up Redis keys
            if redis_client:
                redis_client.delete(f"login_attempts:lockout_test_user")
                redis_client.delete(f"login_locked:lockout_test_user")
            
            yield user

            # Cleanup after test
            db.session.delete(user)
            db.session.commit()
            
            if redis_client:
                redis_client.delete(f"login_attempts:lockout_test_user")
                redis_client.delete(f"login_locked:lockout_test_user")
    
    def test_five_consecutive_failures_trigger_lockout(self, app, setup_test_user):
        """
        Test that 5 consecutive failed login attempts trigger account lockout.
        
        Validates:
        - First 4 attempts return error with remaining attempts
        - 5th attempt triggers lockout
        - Lockout message is returned
        
        Requirements: 1.6
        """
        if not redis_client:
            pytest.skip("Redis not available - lockout mechanism requires Redis")
            
        with app.app_context():
            username = 'lockout_test_user'
            wrong_password = 'wrong_password'
            
            # Attempt 1-4: Should fail but not lock
            for i in range(1, 5):
                access_token, refresh_token, error = AdminAuthService.login(
                    username, wrong_password
                )
                
                assert access_token is None, f"Attempt {i}: Should not return access token"
                assert refresh_token is None, f"Attempt {i}: Should not return refresh token"
                assert error is not None, f"Attempt {i}: Should return error message"
                assert "用户名或密码错误" in error, f"Attempt {i}: Should indicate wrong credentials"
                
                # Check remaining attempts message (except last one before lockout)
                if i < 4:
                    remaining = 5 - i
                    assert f"还剩{remaining}次尝试机会" in error, f"Attempt {i}: Should show remaining attempts"
            
            # Attempt 5: Should trigger lockout
            access_token, refresh_token, error = AdminAuthService.login(
                username, wrong_password
            )
            
            assert access_token is None, "5th attempt: Should not return access token"
            assert refresh_token is None, "5th attempt: Should not return refresh token"
            assert error is not None, "5th attempt: Should return error message"
            assert "锁定" in error, "5th attempt: Should indicate account is locked"
            
            # Verify account is actually locked in Redis
            if redis_client:
                lock_key = f"login_locked:{username}"
                assert redis_client.exists(lock_key) > 0, "Account should be locked in Redis"

    def test_locked_account_cannot_login_with_correct_password(self, app, setup_test_user):
        """
        Test that a locked account cannot login even with correct password.
        
        Validates:
        - After 5 failed attempts, account is locked
        - Correct password is rejected during lockout period
        - Lockout message is returned
        
        Requirements: 1.6
        """
        if not redis_client:
            pytest.skip("Redis not available - lockout mechanism requires Redis")
            
        with app.app_context():
            username = 'lockout_test_user'
            correct_password = 'correct_password'
            wrong_password = 'wrong_password'
            
            # Trigger lockout with 5 failed attempts
            for i in range(5):
                AdminAuthService.login(username, wrong_password)
            
            # Verify account is locked
            if redis_client:
                lock_key = f"login_locked:{username}"
                assert redis_client.exists(lock_key) > 0, "Account should be locked"
            
            # Try to login with CORRECT password - should still be rejected
            access_token, refresh_token, error = AdminAuthService.login(
                username, correct_password
            )
            
            assert access_token is None, "Should not return access token during lockout"
            assert refresh_token is None, "Should not return refresh token during lockout"
            assert error is not None, "Should return error message"
            assert "锁定" in error, "Should indicate account is locked"
            assert "15分钟" in error, "Should mention lockout duration"
    
    def test_account_unlocks_after_15_minutes(self, app, setup_test_user):
        """
        Test that account unlocks after 15 minutes and can login again.
        
        Validates:
        - After lockout expires, login with correct password succeeds
        - Failed attempt counter is reset after successful login
        
        Note: This test uses a shorter lockout duration for testing purposes.
        
        Requirements: 1.6
        """
        if not redis_client:
            pytest.skip("Redis not available - lockout mechanism requires Redis")
            
        with app.app_context():
            username = 'lockout_test_user'
            correct_password = 'correct_password'
            wrong_password = 'wrong_password'
            
            # Trigger lockout with 5 failed attempts
            for i in range(5):
                AdminAuthService.login(username, wrong_password)
            
            # Verify account is locked
            if redis_client:
                lock_key = f"login_locked:{username}"
                assert redis_client.exists(lock_key) > 0, "Account should be locked"
                
                # Manually expire the lock for testing (simulate 15 minutes passing)
                # In production, this would naturally expire after 900 seconds
                redis_client.delete(lock_key)
            
            # Now try to login with correct password - should succeed
            access_token, refresh_token, error = AdminAuthService.login(
                username, correct_password
            )
            
            assert access_token is not None, "Should return access token after lockout expires"
            assert refresh_token is not None, "Should return refresh token after lockout expires"
            assert error is None, "Should not return error after lockout expires"
            
            # Verify failed attempts counter was reset
            if redis_client:
                attempts_key = f"login_attempts:{username}"
                attempts = redis_client.get(attempts_key)
                assert attempts is None, "Failed attempts counter should be reset after successful login"

    def test_successful_login_resets_failed_attempts(self, app, setup_test_user):
        """
        Test that successful login resets the failed attempts counter.
        
        Validates:
        - Failed attempts are tracked
        - Successful login resets the counter
        - Subsequent failed attempts start from 0 again
        
        Requirements: 1.6
        """
        if not redis_client:
            pytest.skip("Redis not available - lockout mechanism requires Redis")
            
        with app.app_context():
            username = 'lockout_test_user'
            correct_password = 'correct_password'
            wrong_password = 'wrong_password'
            
            # Make 3 failed attempts
            for i in range(3):
                AdminAuthService.login(username, wrong_password)
            
            # Verify attempts are tracked
            if redis_client:
                attempts_key = f"login_attempts:{username}"
                attempts = redis_client.get(attempts_key)
                assert attempts is not None, "Failed attempts should be tracked"
                assert int(attempts) == 3, "Should have 3 failed attempts"
            
            # Successful login
            access_token, refresh_token, error = AdminAuthService.login(
                username, correct_password
            )
            
            assert access_token is not None, "Should return access token"
            assert error is None, "Should not return error"
            
            # Verify counter was reset
            if redis_client:
                attempts_key = f"login_attempts:{username}"
                attempts = redis_client.get(attempts_key)
                assert attempts is None, "Failed attempts counter should be reset"
            
            # Make another failed attempt - should start from 1 again
            access_token, refresh_token, error = AdminAuthService.login(
                username, wrong_password
            )
            
            assert "还剩4次尝试机会" in error, "Should show 4 remaining attempts (starting fresh)"
