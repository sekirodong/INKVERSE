"""
Property-based tests for RBAC permission caching.

Tests properties 45 and 47:
- Property 45: Permission cache key format is correct
- Property 47: Permission cache TTL is correct

Requirements: 10.2, 10.4
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.rbac_service import RBACService
from app.admin.models.admin_user import AdminUser
from app.admin.models.role import Role
from app.admin.models.permission import Permission
from app.extensions import db, redis_client


@pytest.mark.usefixtures('app', 'db')
class TestRBACCacheProperties:
    """
    Property-based tests for RBAC permission caching.
    """
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        password=st.text(min_size=6, max_size=20),
        email=st.emails()
    )
    def test_property_45_permission_cache_key_format(
        self, app, db, username, password, email
    ):
        """
        Property 45: Permission cache key format is correct
        
        For any user's permission cache, the Redis key should follow
        the format "user:permissions:{user_id}".
        
        Feature: astryx-admin-system, Property 45: 权限缓存键格式正确
        Validates: Requirements 10.2
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create user
            user, error = RBACService.create_user(
                username=username,
                password=password,
                email=email
            )
            
            # Skip if creation failed due to duplicate
            if error:
                return
            
            user_id = user.id
            
            # Get user permissions (this should cache them)
            permissions = RBACService.get_user_permissions(user_id)
            
            # Verify cache key format
            expected_key = f"user:permissions:{user_id}"
            cached_value = redis_client.get(expected_key)
            
            assert cached_value is not None, \
                f"Cache key {expected_key} should exist in Redis"
            
            # Verify the cached value is valid JSON
            import json
            try:
                cached_permissions = json.loads(cached_value)
                assert isinstance(cached_permissions, list), \
                    "Cached permissions should be a list"
            except json.JSONDecodeError:
                pytest.fail("Cached value should be valid JSON")
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        password=st.text(min_size=6, max_size=20),
        email=st.emails()
    )
    def test_property_47_permission_cache_ttl(
        self, app, db, username, password, email
    ):
        """
        Property 47: Permission cache TTL is correct
        
        For any permission cache, the TTL should be set to 3600 seconds (1 hour).
        
        Feature: astryx-admin-system, Property 47: 权限缓存TTL正确
        Validates: Requirements 10.4
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create user
            user, error = RBACService.create_user(
                username=username,
                password=password,
                email=email
            )
            
            # Skip if creation failed due to duplicate
            if error:
                return
            
            user_id = user.id
            
            # Get user permissions (this should cache them)
            permissions = RBACService.get_user_permissions(user_id)
            
            # Verify cache TTL
            cache_key = f"user:permissions:{user_id}"
            ttl = redis_client.ttl(cache_key)
            
            # TTL should be approximately 3600 seconds (1 hour)
            # Allow some tolerance for execution time
            expected_ttl = 3600
            assert ttl > 0, "TTL should be positive"
            assert ttl <= expected_ttl, \
                f"TTL should not exceed {expected_ttl} seconds, got {ttl}"
            assert ttl >= expected_ttl - 10, \
                f"TTL should be close to {expected_ttl} seconds, got {ttl}"
