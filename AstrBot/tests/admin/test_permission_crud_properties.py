"""
Property-based tests for Permission CRUD operations.

Tests property 8:
- Property 8: Permission CRUD roundtrip consistency

Requirements: 2.3
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.rbac_service import RBACService
from app.admin.models.permission import Permission
from app.extensions import db


@pytest.mark.usefixtures('app')
class TestPermissionCRUDProperties:
    """
    Property-based tests for permission CRUD operations.
    """
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        name=st.text(min_size=3, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        code_suffix=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        perm_type=st.sampled_from(['menu', 'button', 'api']),
        sort_order=st.integers(min_value=0, max_value=100)
    )
    def test_property_8_permission_crud_roundtrip(
        self, app, name, code_suffix, perm_type, sort_order
    ):
        """
        Property 8: Permission CRUD roundtrip consistency
        
        For any permission, after creation it should be readable,
        after update it should reflect changes, and after soft delete
        it should not be returned by queries.
        
        Feature: astryx-admin-system, Property 8: 权限CRUD往返一致性
        Validates: Requirements 2.3
        """
        with app.app_context():
            code = f"test:{code_suffix}"
            
            # Clean up any existing permission with this code
            existing_perm = Permission.query.filter_by(code=code).first()
            if existing_perm:
                db.session.delete(existing_perm)
                db.session.commit()
            
            try:
                # CREATE: Create a new permission
                permission, error = RBACService.create_permission(
                    name=name,
                    code=code,
                    perm_type=perm_type,
                    sort_order=sort_order
                )
                
                assert error is None, f"Permission creation should succeed, but got error: {error}"
                assert permission is not None, "Created permission should not be None"
                assert permission.id is not None, "Created permission should have an ID"
                
                perm_id = permission.id
                
                # READ: Retrieve the created permission
                retrieved_perm = RBACService.get_permission(perm_id)
                
                assert retrieved_perm is not None, "Should be able to retrieve created permission"
                assert retrieved_perm.name == name, "Retrieved name should match"
                assert retrieved_perm.code == code, "Retrieved code should match"
                assert retrieved_perm.type == perm_type, "Retrieved type should match"
                assert retrieved_perm.sort_order == sort_order, "Retrieved sort_order should match"
                assert retrieved_perm.is_deleted is False, "Permission should not be deleted"
                
                # UPDATE: Update the permission's name
                new_name = f"Updated {name}"
                success, error = RBACService.update_permission(
                    permission_id=perm_id,
                    name=new_name
                )
                
                assert success is True, f"Permission update should succeed, but got error: {error}"
                assert error is None, "Update should not return an error"
                
                # READ after UPDATE: Verify the update
                updated_perm = RBACService.get_permission(perm_id)
                
                assert updated_perm is not None, "Should be able to retrieve updated permission"
                assert updated_perm.name == new_name, "Name should be updated"
                assert updated_perm.code == code, "Code should remain unchanged"
                assert updated_perm.type == perm_type, "Type should remain unchanged"
                
                # SOFT DELETE: Delete the permission
                success, error = RBACService.delete_permission(perm_id)
                
                assert success is True, f"Permission deletion should succeed, but got error: {error}"
                assert error is None, "Deletion should not return an error"
                
                # READ after DELETE: Verify the permission is not returned
                deleted_perm = RBACService.get_permission(perm_id)
                
                assert deleted_perm is None, "Soft-deleted permission should not be returned by get_permission"
                
                # Verify the permission still exists in database but is marked as deleted
                db_perm = Permission.query.filter_by(id=perm_id).first()
                assert db_perm is not None, "Permission should still exist in database"
                assert db_perm.is_deleted is True, "Permission should be marked as deleted"
                
            finally:
                # Clean up: hard delete the test permission
                test_perm = Permission.query.filter_by(code=code).first()
                if test_perm:
                    db.session.delete(test_perm)
                    db.session.commit()
