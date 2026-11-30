"""
Property-based tests for logout token blacklisting.

Tests that logout operations correctly add tokens to the Redis blacklist.
Requirements: 1.5, 10.6
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime, timedelta
import time

from app.admin.utils.jwt_utils import JWTUtils
from app.extensions import redis_client


class TestLogoutTokenBlacklistProperties:
    """
    Property-based tests for logout token blacklisting.
    """

    @given(
        user_id=st.integers(min_value=1, max_value=1000000),
        username=st.text(min_size=3, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'), 
            min_codepoint=ord('a'), 
            max_codepoint=ord('z')
        ))
    )
    @settings(max_examples=100, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_4_logout_adds_tokens_to_blacklist(self, app, user_id, username):
        """
        Property 4: 登出令牌加入黑名单
        Feature: astryx-admin-system, Property 4: 登出令牌加入黑名单
        **Validates: Requirements 1.5**
        
        For any admin logout operation, the authentication service should add
        both access token and refresh token to the Redis blacklist.
        """
        with app.app_context():
            # Skip test if Redis is not available
            if not redis_client:
                pytest.skip("Redis not available")
            # Generate tokens for the user
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),  # Convert to string for JWT
                username=username,
                roles=['admin'],
                permissions=['user:read']
            )
            
            # Verify tokens are valid before logout
            access_payload = JWTUtils.verify_token(access_token)
            refresh_payload = JWTUtils.verify_token(refresh_token)
            
            assert access_payload is not None, "Access token should be valid before logout"
            assert refresh_payload is not None, "Refresh token should be valid before logout"
            
            # Get JTIs before blacklisting
            access_jti = access_payload.get('jti')
            refresh_jti = refresh_payload.get('jti')
            
            assert access_jti is not None, "Access token should have JTI"
            assert refresh_jti is not None, "Refresh token should have JTI"
            
            # Verify tokens are not blacklisted initially
            assert not JWTUtils.is_token_blacklisted(access_jti), \
                "Access token should not be blacklisted initially"
            assert not JWTUtils.is_token_blacklisted(refresh_jti), \
                "Refresh token should not be blacklisted initially"
            
            # Perform logout - blacklist both tokens
            JWTUtils.blacklist_tokens(access_token, refresh_token)
            
            # Verify both tokens are now blacklisted
            assert JWTUtils.is_token_blacklisted(access_jti), \
                "Access token should be blacklisted after logout"
            assert JWTUtils.is_token_blacklisted(refresh_jti), \
                "Refresh token should be blacklisted after logout"
            
            # Verify tokens are now invalid (verify_token should return None)
            assert JWTUtils.verify_token(access_token) is None, \
                "Access token should be invalid after blacklisting"
            assert JWTUtils.verify_token(refresh_token) is None, \
                "Refresh token should be invalid after blacklisting"
            
            # Cleanup: Remove from blacklist
            if redis_client:
                redis_client.delete(f"{JWTUtils.BLACKLIST_PREFIX}{access_jti}")
                redis_client.delete(f"{JWTUtils.BLACKLIST_PREFIX}{refresh_jti}")

    @given(
        user_id=st.integers(min_value=1, max_value=1000000),
        username=st.text(min_size=3, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=ord('a'),
            max_codepoint=ord('z')
        ))
    )
    @settings(max_examples=100, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_49_blacklist_tokens_stored_in_redis(self, app, user_id, username):
        """
        Property 49: 登出令牌加入黑名单
        Feature: astryx-admin-system, Property 49: 登出令牌加入黑名单
        **Validates: Requirements 10.6**
        
        For any logout operation, tokens should be stored in Redis blacklist
        with the correct key format: jwt:blacklist:{jti}
        """
        with app.app_context():
            # Skip test if Redis is not available
            if not redis_client:
                pytest.skip("Redis not available")
            
            # Generate tokens
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),  # Convert to string for JWT
                username=username,
                roles=['admin'],
                permissions=['user:read']
            )
            
            # Get token payloads
            access_payload = JWTUtils.verify_token(access_token)
            refresh_payload = JWTUtils.verify_token(refresh_token)
            
            access_jti = access_payload.get('jti')
            refresh_jti = refresh_payload.get('jti')
            
            # Blacklist tokens
            JWTUtils.blacklist_tokens(access_token, refresh_token)
            
            # Verify Redis keys exist with correct format
            access_redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{access_jti}"
            refresh_redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{refresh_jti}"
            
            assert redis_client.exists(access_redis_key) > 0, \
                f"Access token should be in Redis with key: {access_redis_key}"
            assert redis_client.exists(refresh_redis_key) > 0, \
                f"Refresh token should be in Redis with key: {refresh_redis_key}"
            
            # Verify the key format matches the expected pattern
            assert access_redis_key.startswith("jwt:blacklist:"), \
                "Access token blacklist key should start with 'jwt:blacklist:'"
            assert refresh_redis_key.startswith("jwt:blacklist:"), \
                "Refresh token blacklist key should start with 'jwt:blacklist:'"
            
            # Cleanup
            redis_client.delete(access_redis_key)
            redis_client.delete(refresh_redis_key)

    @given(
        user_id=st.integers(min_value=1, max_value=1000000),
        username=st.text(min_size=3, max_size=50, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=ord('a'),
            max_codepoint=ord('z')
        ))
    )
    @settings(max_examples=50, deadline=5000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_50_blacklist_ttl_matches_token_expiration(self, app, user_id, username):
        """
        Property 50: 黑名单令牌TTL正确
        Feature: astryx-admin-system, Property 50: 黑名单令牌TTL正确
        **Validates: Requirements 10.7**
        
        For any blacklisted token, the TTL should equal the token's remaining valid period.
        """
        with app.app_context():
            # Skip test if Redis is not available
            if not redis_client:
                pytest.skip("Redis not available")
            
            # Generate tokens
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=str(user_id),  # Convert to string for JWT
                username=username,
                roles=['admin'],
                permissions=['user:read']
            )
            
            # Get token payloads and expiration times
            access_payload = JWTUtils.verify_token(access_token)
            refresh_payload = JWTUtils.verify_token(refresh_token)
            
            access_jti = access_payload.get('jti')
            refresh_jti = refresh_payload.get('jti')
            access_exp = access_payload.get('exp')
            refresh_exp = refresh_payload.get('exp')
            
            # Calculate expected TTL (remaining time until expiration)
            now = datetime.utcnow().timestamp()
            expected_access_ttl = int(access_exp - now)
            expected_refresh_ttl = int(refresh_exp - now)
            
            # Blacklist tokens
            JWTUtils.blacklist_tokens(access_token, refresh_token)
            
            # Get actual TTL from Redis
            access_redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{access_jti}"
            refresh_redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{refresh_jti}"
            
            actual_access_ttl = redis_client.ttl(access_redis_key)
            actual_refresh_ttl = redis_client.ttl(refresh_redis_key)
            
            # TTL should be close to expected (allow 2 second tolerance for processing time)
            assert actual_access_ttl > 0, "Access token should have positive TTL"
            assert actual_refresh_ttl > 0, "Refresh token should have positive TTL"
            
            # The actual TTL should be close to expected (within 5 seconds tolerance)
            assert abs(actual_access_ttl - expected_access_ttl) <= 5, \
                f"Access token TTL ({actual_access_ttl}s) should match expected ({expected_access_ttl}s)"
            assert abs(actual_refresh_ttl - expected_refresh_ttl) <= 5, \
                f"Refresh token TTL ({actual_refresh_ttl}s) should match expected ({expected_refresh_ttl}s)"
            
            # Verify TTL is reasonable based on token type
            # Access tokens should have TTL <= 900 seconds (15 minutes)
            # Refresh tokens should have TTL <= 604800 seconds (7 days)
            assert actual_access_ttl <= JWTUtils.ACCESS_TOKEN_EXPIRES + 5, \
                f"Access token TTL should not exceed {JWTUtils.ACCESS_TOKEN_EXPIRES} seconds"
            assert actual_refresh_ttl <= JWTUtils.REFRESH_TOKEN_EXPIRES + 5, \
                f"Refresh token TTL should not exceed {JWTUtils.REFRESH_TOKEN_EXPIRES} seconds"
            
            # Cleanup
            redis_client.delete(access_redis_key)
            redis_client.delete(refresh_redis_key)

    def test_blacklist_prevents_token_reuse(self, app):
        """
        Unit test: Verify that blacklisted tokens cannot be reused.
        
        This is a specific example test that complements the property tests.
        Note: This test requires Redis to be running for blacklist functionality
        """
        with app.app_context():
            # Skip test if Redis is not available
            if not redis_client:
                pytest.skip("Redis not available - blacklist functionality requires Redis")
            
            # Create a user and generate tokens
            user_id = "12345"  # Use string for JWT
            username = "testuser"
            
            access_token, refresh_token = JWTUtils.generate_tokens(
                user_id=user_id,
                username=username,
                roles=['admin'],
                permissions=['user:read', 'user:write']
            )
            
            # Verify tokens work before logout
            user_info = JWTUtils.extract_user_info_from_token(access_token)
            assert user_info is not None
            assert user_info['user_id'] == user_id
            assert user_info['username'] == username
            
            # Logout (blacklist tokens)
            JWTUtils.blacklist_tokens(access_token, refresh_token)
            
            # Verify tokens no longer work after logout
            user_info_after = JWTUtils.extract_user_info_from_token(access_token)
            assert user_info_after is None, "Blacklisted token should not return user info"
            
            refresh_info_after = JWTUtils.extract_user_info_from_token(refresh_token)
            assert refresh_info_after is None, "Blacklisted refresh token should not return user info"
            
            # Cleanup
            if redis_client:
                access_payload = JWTUtils.verify_token(access_token) or \
                               JWTUtils.extract_user_info_from_token(access_token)
                # Since token is blacklisted, we need to decode it directly
                from flask_jwt_extended import decode_token
                access_payload = decode_token(access_token)
                refresh_payload = decode_token(refresh_token)
                
                redis_client.delete(f"{JWTUtils.BLACKLIST_PREFIX}{access_payload['jti']}")
                redis_client.delete(f"{JWTUtils.BLACKLIST_PREFIX}{refresh_payload['jti']}")
