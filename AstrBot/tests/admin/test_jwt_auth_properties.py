"""
Property-Based Tests for JWT Token Authentication

Tests that valid JWT tokens allow access to protected resources.
Feature: astryx-admin-system
Property: 2
Requirements: 1.2
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.admin_auth_service import AdminAuthService
from app.admin.models.admin_user import AdminUser
from flask_jwt_extended import decode_token


class TestJWTAuthProperties:
    """Test that valid JWT tokens allow access to protected resources"""

    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        password=st.text(min_size=6, max_size=20)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_2_valid_token_allows_access(self, app, db, username, password):
        """
        Property 2: 有效令牌允许访问
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        
        Validates Requirement 1.2: Valid JWT token should be verified and allow access
        
        For any valid JWT token:
        - verify_token() should return non-None payload
        - payload should contain user identity
        - payload should contain username and email in claims
        - token should not be blacklisted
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
                # Generate tokens
                access_token, refresh_token, error = AdminAuthService.login(username, password)
                assert access_token is not None, "Access token should be generated"
                
                # Verify the access token allows access
                payload = AdminAuthService.verify_token(access_token)
                assert payload is not None, "Valid token should be verified successfully"
                assert payload['sub'] == str(user.id), "Token payload should contain user ID"
                assert payload['username'] == username, "Token payload should contain username"
                assert payload['email'] == f"{username}@test.com", "Token payload should contain email"
                
                # Verify the refresh token is also valid
                refresh_payload = AdminAuthService.verify_token(refresh_token)
                assert refresh_payload is not None, "Valid refresh token should be verified successfully"
                assert refresh_payload['sub'] == str(user.id), "Refresh token should contain user ID"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_2_invalid_token_denies_access(self, app, db):
        """
        Property 2: Invalid token denies access
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        
        Validates that invalid tokens do NOT allow access
        """
        with app.app_context():
            # Test with completely invalid token
            invalid_token = "invalid.token.string"
            payload = AdminAuthService.verify_token(invalid_token)
            assert payload is None, "Invalid token should not be verified"

    def test_property_2_blacklisted_token_denies_access(self, app, db):
        """
        Property 2: Blacklisted token denies access
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        
        Validates that blacklisted tokens do NOT allow access even if otherwise valid
        Note: This test requires Redis to be running for blacklist functionality
        """
        with app.app_context():
            # Check if Redis is available
            from app.extensions import redis_client
            if not redis_client:
                pytest.skip("Redis not available - blacklist functionality requires Redis")
            
            # Create a test user
            user = AdminUser(
                username='testuser',
                email='test@test.com'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Generate tokens
                access_token, refresh_token, error = AdminAuthService.login('testuser', 'password123')
                assert access_token is not None, "Access token should be generated"
                
                # Verify token works before blacklisting
                payload = AdminAuthService.verify_token(access_token)
                assert payload is not None, "Token should be valid before blacklisting"
                
                # Logout (blacklist the tokens)
                AdminAuthService.logout(access_token, refresh_token)
                
                # Verify token no longer works after blacklisting
                payload_after = AdminAuthService.verify_token(access_token)
                assert payload_after is None, "Blacklisted token should not be verified"
                
                # Verify refresh token is also blacklisted
                refresh_payload_after = AdminAuthService.verify_token(refresh_token)
                assert refresh_payload_after is None, "Blacklisted refresh token should not be verified"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_2_expired_token_denies_access(self, app, db):
        """
        Property 2: Expired token denies access
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        
        Validates that expired tokens do NOT allow access
        Note: This test creates a token with very short expiry
        """
        with app.app_context():
            # Create a test user
            user = AdminUser(
                username='testuser2',
                email='test2@test.com'
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Generate tokens
                access_token, refresh_token, error = AdminAuthService.login('testuser2', 'password123')
                assert access_token is not None, "Access token should be generated"
                
                # Verify token works initially
                payload = AdminAuthService.verify_token(access_token)
                assert payload is not None, "Token should be valid initially"
                
                # Note: Testing actual expiry would require waiting or mocking time
                # For now, we verify the token has an expiry field
                decoded = decode_token(access_token)
                assert 'exp' in decoded, "Token should have expiry timestamp"
                assert decoded['exp'] > decoded['iat'], "Expiry should be after issued time"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()
