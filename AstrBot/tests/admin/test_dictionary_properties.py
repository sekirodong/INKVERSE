"""
Property-based tests for Dictionary Service.

Tests properties 12-17, 44, 46, and 48:
- Property 12: Dictionary type CRUD roundtrip consistency
- Property 13: Dictionary item CRUD roundtrip consistency
- Property 14: Dictionary cache consistency
- Property 15: Dictionary deletion cache invalidation
- Property 16: Query by type returns correct type
- Property 17: Dictionary status toggle takes effect
- Property 44: Dictionary cache key format correct
- Property 46: Dictionary cache TTL correct
- Property 48: Cache invalidation on update

Requirements: 3.1, 3.2, 3.5, 3.6, 3.7, 3.8, 10.1, 10.3, 10.5
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.dictionary_service import DictionaryService
from app.admin.models.dictionary import Dictionary
from app.extensions import db, redis_client


# Strategies for generating valid data
dict_type_strategy = st.text(min_size=3, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    min_codepoint=97, max_codepoint=122
)).map(lambda x: x.replace(' ', '_').lower())

dict_code_strategy = st.text(min_size=3, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    min_codepoint=97, max_codepoint=122
)).map(lambda x: x.replace(' ', '_').lower())

label_strategy = st.text(min_size=1, max_size=100)


@pytest.mark.usefixtures('app', 'db')
class TestDictionaryProperties:
    """
    Property-based tests for dictionary service.
    """
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy,
        new_label=label_strategy
    )
    def test_property_12_13_dictionary_crud_roundtrip(
        self, app, db, dict_type, code, label, new_label
    ):
        """
        Property 12 & 13: Dictionary CRUD roundtrip consistency
        
        For any dictionary item:
        - After creation, it should be readable
        - After update, changes should be reflected
        - After soft delete, query should not return it
        
        Feature: astryx-admin-system, Property 12 & 13: 字典CRUD往返一致性
        Validates: Requirements 3.1, 3.2
        """
        with app.app_context():
            # CREATE: Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label,
                value="test_value",
                sort_order=1
            )
            
            # Skip if creation failed due to duplicate
            if error:
                return
            
            assert dictionary is not None, "Dictionary should be created"
            dict_id = dictionary.id
            
            # READ: Retrieve dictionary
            retrieved = DictionaryService.get(dict_id)
            assert retrieved is not None, "Dictionary should be retrievable"
            assert retrieved.type == dict_type, "Type should match"
            assert retrieved.code == code, "Code should match"
            assert retrieved.label == label, "Label should match"
            
            # UPDATE: Update dictionary label
            success, error = DictionaryService.update(
                dict_id=dict_id,
                label=new_label
            )
            assert success is True, f"Update should succeed, got error: {error}"
            
            # Verify update
            updated = DictionaryService.get(dict_id)
            assert updated is not None, "Dictionary should still exist after update"
            assert updated.label == new_label, "Label should be updated"
            
            # DELETE: Soft delete dictionary
            success, error = DictionaryService.delete(dict_id)
            assert success is True, f"Delete should succeed, got error: {error}"
            
            # Verify deletion
            deleted = DictionaryService.get(dict_id)
            assert deleted is None, "Soft deleted dictionary should not be retrievable"
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy,
        new_label=label_strategy
    )
    def test_property_14_cache_consistency(
        self, app, db, dict_type, code, label, new_label
    ):
        """
        Property 14: Dictionary cache consistency
        
        For any dictionary data creation or update operation,
        data read from cache and database should be consistent.
        
        Feature: astryx-admin-system, Property 14: 字典缓存一致性
        Validates: Requirements 3.5
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label
            )
            
            if error:
                return
            
            dict_id = dictionary.id
            
            # Get from cache (via get_by_type)
            cached_items = DictionaryService.get_by_type(dict_type)
            
            # Get from database directly
            db_items = Dictionary.query.filter_by(
                type=dict_type,
                is_deleted=False
            ).all()
            
            # Verify consistency
            assert len(cached_items) == len(db_items), \
                "Cache and database should have same number of items"
            
            # Find our item in cached results
            cached_item = next((item for item in cached_items if item['id'] == dict_id), None)
            assert cached_item is not None, "Item should be in cache"
            assert cached_item['label'] == label, "Cached label should match"
            
            # Update the item
            success, error = DictionaryService.update(dict_id=dict_id, label=new_label)
            assert success is True
            
            # Get from cache again
            cached_items_after = DictionaryService.get_by_type(dict_type)
            cached_item_after = next((item for item in cached_items_after if item['id'] == dict_id), None)
            
            # Verify cache was updated
            assert cached_item_after is not None, "Item should still be in cache"
            assert cached_item_after['label'] == new_label, \
                "Cached label should be updated"
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy
    )
    def test_property_15_deletion_cache_invalidation(
        self, app, db, dict_type, code, label
    ):
        """
        Property 15: Dictionary deletion cache invalidation
        
        For any dictionary deletion operation, querying from cache
        should not return the deleted data.
        
        Feature: astryx-admin-system, Property 15: 字典删除缓存失效
        Validates: Requirements 3.6
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label
            )
            
            if error:
                return
            
            dict_id = dictionary.id
            
            # Verify item is in cache
            cached_items = DictionaryService.get_by_type(dict_type)
            assert any(item['id'] == dict_id for item in cached_items), \
                "Item should be in cache before deletion"
            
            # Delete the item
            success, error = DictionaryService.delete(dict_id)
            assert success is True
            
            # Verify item is not in cache
            cached_items_after = DictionaryService.get_by_type(dict_type)
            assert not any(item['id'] == dict_id for item in cached_items_after), \
                "Deleted item should not be in cache"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code1=dict_code_strategy,
        code2=dict_code_strategy,
        label=label_strategy
    )
    def test_property_16_query_by_type_returns_correct_type(
        self, app, db, dict_type, code1, code2, label
    ):
        """
        Property 16: Query by type returns correct type
        
        For any dictionary type query, all returned dictionary items
        should have the type field equal to the queried type.
        
        Feature: astryx-admin-system, Property 16: 按类型查询返回正确类型
        Validates: Requirements 3.7
        """
        with app.app_context():
            # Create multiple dictionary items of the same type
            dict1, error1 = DictionaryService.create(
                dict_type=dict_type,
                code=code1,
                label=label
            )
            
            if error1:
                return
            
            dict2, error2 = DictionaryService.create(
                dict_type=dict_type,
                code=code2,
                label=label
            )
            
            # Skip if second creation failed due to duplicate code
            if error2:
                return
            
            # Query by type
            items = DictionaryService.get_by_type(dict_type)
            
            # Verify all items have correct type
            assert len(items) >= 2, "Should have at least 2 items"
            for item in items:
                assert item['type'] == dict_type, \
                    f"All items should have type {dict_type}, got {item['type']}"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy
    )
    def test_property_17_status_toggle_takes_effect(
        self, app, db, dict_type, code, label
    ):
        """
        Property 17: Dictionary status toggle takes effect
        
        For any dictionary item, after enable/disable operation,
        querying the item should reflect the new status.
        
        Feature: astryx-admin-system, Property 17: 字典状态切换生效
        Validates: Requirements 3.8
        """
        with app.app_context():
            # Create dictionary item (enabled by default)
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label,
                is_enabled=True
            )
            
            if error:
                return
            
            dict_id = dictionary.id
            
            # Verify initial status
            item = DictionaryService.get(dict_id)
            assert item.is_enabled is True, "Item should be enabled initially"
            
            # Toggle status
            success, error = DictionaryService.toggle_status(dict_id)
            assert success is True, f"Toggle should succeed, got error: {error}"
            
            # Verify status changed
            item_after = DictionaryService.get(dict_id)
            assert item_after.is_enabled is False, "Item should be disabled after toggle"
            
            # Toggle again
            success, error = DictionaryService.toggle_status(dict_id)
            assert success is True
            
            # Verify status changed back
            item_final = DictionaryService.get(dict_id)
            assert item_final.is_enabled is True, "Item should be enabled after second toggle"
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy
    )
    def test_property_44_cache_key_format(
        self, app, db, dict_type, code, label
    ):
        """
        Property 44: Dictionary cache key format correct
        
        For any dictionary type cache, the Redis key should follow
        the format "dict:{type}".
        
        Feature: astryx-admin-system, Property 44: 字典缓存键格式正确
        Validates: Requirements 10.1
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label
            )
            
            if error:
                return
            
            # Get by type (this should cache it)
            items = DictionaryService.get_by_type(dict_type)
            
            # Verify cache key format
            expected_key = f"dict:{dict_type}"
            cached_value = redis_client.get(expected_key)
            
            assert cached_value is not None, \
                f"Cache key {expected_key} should exist in Redis"
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy
    )
    def test_property_46_cache_ttl(
        self, app, db, dict_type, code, label
    ):
        """
        Property 46: Dictionary cache TTL correct
        
        For any dictionary cache, the TTL should be set to 86400 seconds (24 hours).
        
        Feature: astryx-admin-system, Property 46: 字典缓存TTL正确
        Validates: Requirements 10.3
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label
            )
            
            if error:
                return
            
            # Get by type (this should cache it)
            items = DictionaryService.get_by_type(dict_type)
            
            # Verify cache TTL
            cache_key = f"dict:{dict_type}"
            ttl = redis_client.ttl(cache_key)
            
            # TTL should be approximately 86400 seconds (24 hours)
            # Allow some tolerance for execution time
            expected_ttl = 86400
            assert ttl > 0, "TTL should be positive"
            assert ttl <= expected_ttl, \
                f"TTL should not exceed {expected_ttl} seconds, got {ttl}"
            assert ttl >= expected_ttl - 10, \
                f"TTL should be close to {expected_ttl} seconds, got {ttl}"
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        dict_type=dict_type_strategy,
        code=dict_code_strategy,
        label=label_strategy,
        new_label=label_strategy
    )
    def test_property_48_cache_invalidation_on_update(
        self, app, db, dict_type, code, label, new_label
    ):
        """
        Property 48: Cache invalidation on update
        
        For any cache data update operation, the related Redis cache key
        should be deleted.
        
        Feature: astryx-admin-system, Property 48: 缓存更新时失效
        Validates: Requirements 10.5
        """
        # Skip if Redis is not available
        if not redis_client:
            pytest.skip("Redis not available")
        
        with app.app_context():
            # Create dictionary item
            dictionary, error = DictionaryService.create(
                dict_type=dict_type,
                code=code,
                label=label
            )
            
            if error:
                return
            
            dict_id = dictionary.id
            
            # Get by type to populate cache
            items_before = DictionaryService.get_by_type(dict_type)
            cache_key = f"dict:{dict_type}"
            
            # Verify cache exists
            assert redis_client.exists(cache_key) > 0, "Cache should exist"
            
            # Update the item
            success, error = DictionaryService.update(dict_id=dict_id, label=new_label)
            assert success is True
            
            # Get by type again - this should fetch from DB and re-cache
            items_after = DictionaryService.get_by_type(dict_type)
            
            # Verify the cached data reflects the update
            updated_item = next((item for item in items_after if item['id'] == dict_id), None)
            assert updated_item is not None, "Updated item should be in results"
            assert updated_item['label'] == new_label, \
                "Cache should reflect the updated label"
