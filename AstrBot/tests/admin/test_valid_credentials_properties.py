"""
Property-Based Tests for Valid Credentials Token Generation

Tests that valid credentials generate valid JWT tokens.
Feature: astryx-admin-system
Property: 1
Requirements: 1.1
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.admin_auth_service import AdminAuthService
from app.admin.models.admin_user import AdminUser
from flask_jwt_extended import decode_token


class TestValidCredentialsGenerateTokens:
    """Test that valid credentials generate valid JWT tokens"""

    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        password=st.text(min_size=6, max_size=20)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_1_valid_credentials_generate_tokens(self, app, db, username, password):
        """
        Property 1: 有效凭据生成令牌
        Feature: astryx-admin-system, Property 1: 有效凭据生成令牌
        
        Validates Requirement 1.1: Valid admin username and password should return valid JWT tokens
        
        For any valid admin user with correct credentials:
        - login() should return non-None access_token
        - login() should return non-None refresh_token
        - login() should return None error
        - access_token should be decodable
        - refresh_token should be decodable
        - decoded token should contain user identity
        """
        with app.app_context():
            # Create a test user with known credentials
            user = AdminUser(
                username=username,
                email=f"{username}@test.com"
            )
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            try:
                # Attempt login with valid credentials
                access_token, refresh_token, error = AdminAuthService.login(username, password)
                
                # Verify tokens are generated
                assert access_token is not None, "Access token should be generated for valid credentials"
                assert refresh_token is not None, "Refresh token should be generated for valid credentials"
                assert error is None, "Error should be None for valid credentials"
                
                # Verify access token is valid and decodable
                decoded_access = decode_token(access_token)
                assert decoded_access is not None, "Access token should be decodable"
                assert decoded_access['sub'] == str(user.id), "Access token should contain user ID as string"
                assert decoded_access['username'] == username, "Access token should contain username"
                
                # Verify refresh token is valid and decodable
                decoded_refresh = decode_token(refresh_token)
                assert decoded_refresh is not None, "Refresh token should be decodable"
                assert decoded_refresh['sub'] == str(user.id), "Refresh token should contain user ID as string"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_1_invalid_credentials_no_tokens(self, app, db):
        """
        Property 1: Invalid credentials do not generate tokens
        Feature: astryx-admin-system, Property 1: 有效凭据生成令牌
        
        Validates that invalid credentials do NOT generate tokens
        """
        with app.app_context():
            # Create a test user
            user = AdminUser(
                username='testuser',
                email='test@test.com'
            )
            user.set_password('correct_password')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Attempt login with wrong password
                access_token, refresh_token, error = AdminAuthService.login('testuser', 'wrong_password')
                
                # Verify no tokens are generated
                assert access_token is None, "Access token should not be generated for invalid credentials"
                assert refresh_token is None, "Refresh token should not be generated for invalid credentials"
                assert error is not None, "Error message should be returned for invalid credentials"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()

    def test_property_1_nonexistent_user_no_tokens(self, app, db):
        """
        Property 1: Non-existent user does not generate tokens
        Feature: astryx-admin-system, Property 1: 有效凭据生成令牌
        
        Validates that non-existent users do NOT generate tokens
        """
        with app.app_context():
            # Attempt login with non-existent user
            access_token, refresh_token, error = AdminAuthService.login('nonexistent_user', 'any_password')
            
            # Verify no tokens are generated
            assert access_token is None, "Access token should not be generated for non-existent user"
            assert refresh_token is None, "Refresh token should not be generated for non-existent user"
            assert error is not None, "Error message should be returned for non-existent user"

    def test_property_1_inactive_user_no_tokens(self, app, db):
        """
        Property 1: Inactive user does not generate tokens
        Feature: astryx-admin-system, Property 1: 有效凭据生成令牌
        
        Validates that inactive users do NOT generate tokens even with valid credentials
        """
        with app.app_context():
            # Create an inactive user
            user = AdminUser(
                username='inactive_user',
                email='inactive@test.com',
                is_active=False
            )
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            try:
                # Attempt login with valid credentials but inactive account
                access_token, refresh_token, error = AdminAuthService.login('inactive_user', 'password123')
                
                # Verify no tokens are generated
                assert access_token is None, "Access token should not be generated for inactive user"
                assert refresh_token is None, "Refresh token should not be generated for inactive user"
                assert error is not None, "Error message should be returned for inactive user"
                assert "禁用" in error, "Error should indicate account is disabled"
                
            finally:
                # Clean up
                db.session.delete(user)
                db.session.commit()
