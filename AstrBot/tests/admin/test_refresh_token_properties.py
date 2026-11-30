"""
Property-Based Tests for Refresh Token Functionality

Tests that valid refresh tokens can generate new access tokens.
Feature: astryx-admin-system
Property: 3
Requirements: 1.4
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.admin_auth_service import AdminAuthService
from app.admin.models.admin_user import AdminUser
from flask_jwt_extended import decode_token
import time


class TestRefreshTokenProperties:
    """Test that valid refresh tokens generate new access tokens"""

    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        password=st.text(min_size=6, max_size=20)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_3_refresh_token_generates_new_token(self, app, db, username, password):
        """
        Property 3: 刷新令牌生成新令牌
        Feature: astryx-admin-system, Property 3: 刷新令牌生成新令牌
        
        Validates Requirement 1.4: Valid refresh token should generate new access token
        
        For any valid refresh token:
        - refresh_token() should return non-None new access token
        - refresh_token() should return None error
        - new access token should be valid and decodable
        - new access token should contain same user identity
        - new access token should have different JWT ID (jti) from original
        """
        with app.app_context():
            # Create a test user
            user = AdminUser(
                username=username,
                email=f"{username}@test.com"
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            try:
                # Generate initial tokens
                original_access_token, refresh_token, error = AdminAuthService.login(username, password)
                assert original_access_token is not None, "Original access token should be generated"
                assert refresh_token is not None, "Refresh token should be generated"
                assert error is None, "No error should occur during login"
                
                # Decode original access token
                original_decoded = decode_token(original_access_token)
                original_jti = original_decoded.get('jti')
                
                # Use refresh token to get new access token
                new_access_token, refresh_error = AdminAuthService.refresh_token(refresh_token)
                
                # Verify new access token is generated
                assert new_access_token is not None, "New access token should be generated from refresh token"
                assert refresh_error is None, "No error should occur during token refresh"
                
                # Verify new access token is valid
                new_decoded = decode_token(new_access_token)
                assert new_decoded is not None, "New access token should be decodable"
                assert new_decoded['sub'] == str(user.id), "New token should contain same user ID"
                assert new_decoded['username'] == username, "New token should contain same username"
                assert new_decoded['email'] == f"{username}@test.com", "New token should contain same email"
                
                # Verify new token has different JTI (is actually a new token)
                new_jti = new_decoded.get('jti')
                assert new_jti != original_jti, "New token should have different JWT ID from original"
                
                # Verify both tokens are valid
                original_payload = AdminAuthService.verify_token(original_access_token)
                new_payload = AdminAuthService.verify_token(new_access_token)
                assert original_payload is not None, "Original token should still be valid"
                assert new_payload is not None, "New token should be valid"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_3_invalid_refresh_token_fails(self, app, db):
        """
        Property 3: Invalid refresh token fails to generate new token
        Feature: astryx-admin-system, Property 3: 刷新令牌生成新令牌
        
        Validates that invalid refresh tokens do NOT generate new access tokens
        """
        with app.app_context():
            # Test with completely invalid token
            invalid_token = "invalid.refresh.token"
            new_access_token, error = AdminAuthService.refresh_token(invalid_token)
            
            assert new_access_token is None, "Invalid refresh token should not generate new access token"
            assert error is not None, "Error message should be returned for invalid refresh token"

    def test_property_3_blacklisted_refresh_token_fails(self, app, db):
        """
        Property 3: Blacklisted refresh token fails to generate new token
        Feature: astryx-admin-system, Property 3: 刷新令牌生成新令牌
        
        Validates that blacklisted refresh tokens do NOT generate new access tokens
        Note: This test requires Redis to be running for blacklist functionality
        """
        with app.app_context():
            # Check if Redis is available
            from app.extensions import redis_client
            if not redis_client:
                pytest.skip("Redis not available - blacklist functionality requires Redis")
            
            # Create a test user
            user = AdminUser(
                username='testuser_refresh',
                email='testrefresh@test.com'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Generate tokens
                access_token, refresh_token, error = AdminAuthService.login('testuser_refresh', 'password123')
                assert refresh_token is not None, "Refresh token should be generated"
                
                # Verify refresh token works before blacklisting
                new_token_before, error_before = AdminAuthService.refresh_token(refresh_token)
                assert new_token_before is not None, "Refresh token should work before blacklisting"
                
                # Logout (blacklist the tokens)
                AdminAuthService.logout(access_token, refresh_token)
                
                # Try to use blacklisted refresh token
                new_token_after, error_after = AdminAuthService.refresh_token(refresh_token)
                assert new_token_after is None, "Blacklisted refresh token should not generate new token"
                assert error_after is not None, "Error should be returned for blacklisted refresh token"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_3_inactive_user_refresh_fails(self, app, db):
        """
        Property 3: Refresh token for inactive user fails
        Feature: astryx-admin-system, Property 3: 刷新令牌生成新令牌
        
        Validates that refresh tokens for inactive users do NOT generate new access tokens
        """
        with app.app_context():
            # Create an active user
            user = AdminUser(
                username='testuser_inactive',
                email='testinactive@test.com',
                is_active=True
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Generate tokens while user is active
                access_token, refresh_token, error = AdminAuthService.login('testuser_inactive', 'password123')
                assert refresh_token is not None, "Refresh token should be generated"
                
                # Deactivate the user
                user.is_active = False
                db.session.commit()
                
                # Try to use refresh token after user is deactivated
                new_token, error = AdminAuthService.refresh_token(refresh_token)
                assert new_token is None, "Refresh token should not work for inactive user"
                assert error is not None, "Error should be returned for inactive user"
                assert "禁用" in error or "不存在" in error, "Error should indicate user is disabled or not found"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()
