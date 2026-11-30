"""
Property-based tests for JWT token authentication.

Tests that valid JWT tokens allow access to protected resources.
Requirements: 1.2
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime, timedelta

from app.admin.utils.jwt_utils import JWTUtils
from app.admin.models import AdminUser, Role
from app.extensions import db, redis_client


class TestJWTTokenProperties:
    """
    Property-based tests for JWT token authentication.
    """

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000),
        roles=st.lists(st.text(min_size=1, max_size=20), min_size=0, max_size=5),
        permissions=st.lists(st.text(min_size=1, max_size=50), min_size=0, max_size=10)
    )
    def test_property_2_valid_token_allows_access(self, app, username, user_id, roles, permissions):
        """
        Property 2: Valid tokens allow access
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2**
        
        For any valid JWT token, when accessing protected APIs,
        the authentication service should verify the token and allow access.
        """
        with app.app_context():
            # Generate valid tokens (convert user_id to string as JWT expects string identity)
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username,
                roles=roles,
                permissions=permissions
            )
            
            # Verify the access token is valid
            payload = JWTUtils.verify_token(access_token)
            
            # Assert token verification succeeds
            assert payload is not None, "Valid token should be verified successfully"
            
            # Assert payload contains correct user information
            assert payload.get('sub') == str(user_id), "Token should contain correct user_id"
            assert payload.get('username') == username, "Token should contain correct username"
            assert payload.get('roles') == roles, "Token should contain correct roles"
            assert payload.get('permissions') == permissions, "Token should contain correct permissions"
            assert payload.get('type') == 'access', "Token type should be 'access'"
            
            # Assert token has required JWT fields
            assert 'jti' in payload, "Token should have JWT ID (jti)"
            assert 'exp' in payload, "Token should have expiration time (exp)"
            assert 'iat' in payload, "Token should have issued at time (iat)"
            
            # Assert token is not blacklisted
            jti = payload.get('jti')
            is_blacklisted = JWTUtils.is_token_blacklisted(jti)
            assert not is_blacklisted, "Newly generated token should not be blacklisted"
            
            # Assert token expiration is in the future
            exp_timestamp = payload.get('exp')
            from datetime import timezone
            now_timestamp = datetime.now(timezone.utc).timestamp()
            assert exp_timestamp > now_timestamp, "Token expiration should be in the future"
            
            # Assert token expiration is within expected range (15 minutes)
            # The expiration should be approximately ACCESS_TOKEN_EXPIRES seconds from now
            time_until_expiration = exp_timestamp - now_timestamp
            # Allow reasonable tolerance (up to 60 seconds) for test execution time and clock differences
            assert 0 < time_until_expiration <= JWTUtils.ACCESS_TOKEN_EXPIRES + 60, \
                f"Token should expire in approximately {JWTUtils.ACCESS_TOKEN_EXPIRES} seconds, but expires in {time_until_expiration} seconds"

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000)
    )
    def test_property_2_valid_refresh_token_verifiable(self, app, username, user_id):
        """
        Property 2: Valid refresh tokens are verifiable
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2**
        
        For any valid refresh token, the authentication service should
        verify it successfully.
        """
        with app.app_context():
            # Generate tokens (convert user_id to string)
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username
            )
            
            # Verify the refresh token
            payload = JWTUtils.verify_token(refresh_token)
            
            # Assert token verification succeeds
            assert payload is not None, "Valid refresh token should be verified successfully"
            
            # Assert payload contains correct information
            assert payload.get('sub') == str(user_id), "Refresh token should contain correct user_id"
            assert payload.get('type') == 'refresh', "Token type should be 'refresh'"
            assert 'token_id' in payload, "Refresh token should have token_id"
            
            # Assert token is not blacklisted
            jti = payload.get('jti')
            is_blacklisted = JWTUtils.is_token_blacklisted(jti)
            assert not is_blacklisted, "Newly generated refresh token should not be blacklisted"

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000)
    )
    def test_property_2_extract_user_info_from_valid_token(self, app, username, user_id):
        """
        Property 2: User information can be extracted from valid tokens
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2**
        
        For any valid JWT token, user information should be extractable
        and match the original data.
        """
        with app.app_context():
            # Generate tokens with specific user info (convert user_id to string)
            roles = ['admin', 'user']
            permissions = ['user:read', 'user:create', 'user:update']
            
            access_token, _ = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username,
                roles=roles,
                permissions=permissions
            )
            
            # Extract user info from token
            user_info = JWTUtils.extract_user_info_from_token(access_token)
            
            # Assert extraction succeeds
            assert user_info is not None, "User info should be extractable from valid token"
            
            # Assert extracted info matches original data
            assert user_info['user_id'] == str(user_id), "Extracted user_id should match"
            assert user_info['username'] == username, "Extracted username should match"
            assert user_info['roles'] == roles, "Extracted roles should match"
            assert user_info['permissions'] == permissions, "Extracted permissions should match"
            assert user_info['type'] == 'access', "Extracted type should be 'access'"

    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000)
    )
    def test_property_2_blacklisted_token_rejected(self, app, username, user_id):
        """
        Property 2: Blacklisted tokens are rejected
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2, 1.5**
        
        For any token that has been blacklisted, verification should fail
        and access should be denied.
        """
        # Skip test if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available for blacklist testing")
        
        with app.app_context():
            # Generate tokens (convert user_id to string)
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username
            )
            
            # Verify token is initially valid
            payload = JWTUtils.verify_token(access_token)
            assert payload is not None, "Token should be valid before blacklisting"
            
            # Blacklist the tokens
            JWTUtils.blacklist_tokens(access_token, refresh_token)
            
            # Verify token is now rejected
            payload_after = JWTUtils.verify_token(access_token)
            assert payload_after is None, "Blacklisted token should be rejected"
            
            # Verify refresh token is also rejected
            refresh_payload_after = JWTUtils.verify_token(refresh_token)
            assert refresh_payload_after is None, "Blacklisted refresh token should be rejected"

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        invalid_token=st.one_of(
            st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
            st.just('invalid.token.string'),
            st.just(''),
            st.just('eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature'),
        )
    )
    def test_property_2_invalid_token_rejected(self, app, invalid_token):
        """
        Property 2: Invalid tokens are rejected
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2**
        
        For any invalid JWT token, verification should fail and
        access should be denied.
        """
        with app.app_context():
            # Verify invalid token is rejected
            payload = JWTUtils.verify_token(invalid_token)
            assert payload is None, "Invalid token should be rejected"
            
            # Verify user info extraction fails
            user_info = JWTUtils.extract_user_info_from_token(invalid_token)
            assert user_info is None, "User info extraction should fail for invalid token"

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000),
        num_permissions=st.integers(min_value=0, max_value=20)
    )
    def test_property_2_token_with_many_permissions(self, app, username, user_id, num_permissions):
        """
        Property 2: Tokens with many permissions are handled correctly
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2**
        
        For any valid token with varying numbers of permissions,
        verification should succeed and all permissions should be preserved.
        """
        with app.app_context():
            # Generate permissions list
            permissions = [f'permission:{i}' for i in range(num_permissions)]
            
            # Generate token (convert user_id to string)
            access_token, _ = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username,
                permissions=permissions
            )
            
            # Verify token
            payload = JWTUtils.verify_token(access_token)
            assert payload is not None, "Token with many permissions should be valid"
            
            # Verify all permissions are preserved
            token_permissions = payload.get('permissions', [])
            assert len(token_permissions) == num_permissions, \
                f"Token should contain all {num_permissions} permissions"
            assert token_permissions == permissions, "All permissions should be preserved correctly"

    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        user_id=st.integers(min_value=1, max_value=1000000)
    )
    def test_property_2_token_expiration_time_correct(self, app, username, user_id):
        """
        Property 2: Token expiration time is set correctly
        Feature: astryx-admin-system, Property 2: 有效令牌允许访问
        **Validates: Requirements 1.2, 1.3**
        
        For any valid token, the expiration time should be set correctly
        according to the configured token lifetime.
        """
        with app.app_context():
            # Record time before token generation
            from datetime import timezone
            before_time = datetime.now(timezone.utc).timestamp()
            
            # Generate tokens (convert user_id to string)
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),
                username=username
            )
            
            # Record time after token generation
            after_time = datetime.now(timezone.utc).timestamp()
            
            # Get token expiration
            access_exp = JWTUtils.get_token_expiration(access_token)
            refresh_exp = JWTUtils.get_token_expiration(refresh_token)
            
            # Verify expiration times are set
            assert access_exp is not None, "Access token should have expiration time"
            assert refresh_exp is not None, "Refresh token should have expiration time"
            
            # Verify access token expiration is approximately 15 minutes from now
            expected_access_exp_min = before_time + JWTUtils.ACCESS_TOKEN_EXPIRES - 2
            expected_access_exp_max = after_time + JWTUtils.ACCESS_TOKEN_EXPIRES + 2
            assert expected_access_exp_min <= access_exp <= expected_access_exp_max, \
                f"Access token expiration should be approximately 15 minutes from now, got {access_exp}, expected between {expected_access_exp_min} and {expected_access_exp_max}"
            
            # Verify refresh token expiration is approximately 7 days from now
            expected_refresh_exp_min = before_time + JWTUtils.REFRESH_TOKEN_EXPIRES - 2
            expected_refresh_exp_max = after_time + JWTUtils.REFRESH_TOKEN_EXPIRES + 2
            assert expected_refresh_exp_min <= refresh_exp <= expected_refresh_exp_max, \
                f"Refresh token expiration should be approximately 7 days from now"
