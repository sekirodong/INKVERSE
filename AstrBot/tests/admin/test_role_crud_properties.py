"""
Property-based tests for Role CRUD operations.

Tests property 7:
- Property 7: Role CRUD roundtrip consistency

Requirements: 2.2
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.rbac_service import RBACService
from app.admin.models.role import Role
from app.extensions import db


@pytest.mark.usefixtures('app')
class TestRoleCRUDProperties:
    """
    Property-based tests for role CRUD operations.
    """
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        name=st.text(min_size=3, max_size=30, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        description=st.text(min_size=5, max_size=100, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'),
            min_codepoint=32, max_codepoint=122
        ))
    )
    def test_property_7_role_crud_roundtrip(
        self, app, name, description
    ):
        """
        Property 7: Role CRUD roundtrip consistency
        
        For any role, after creation it should be readable,
        after update it should reflect changes, and after soft delete
        it should not be returned by queries.
        
        Feature: astryx-admin-system, Property 7: 角色CRUD往返一致性
        Validates: Requirements 2.2
        """
        with app.app_context():
            # Clean up any existing role with this name
            existing_role = Role.query.filter_by(name=name).first()
            if existing_role:
                db.session.delete(existing_role)
                db.session.commit()
            
            try:
                # CREATE: Create a new role
                role, error = RBACService.create_role(
                    name=name,
                    description=description
                )
                
                assert error is None, f"Role creation should succeed, but got error: {error}"
                assert role is not None, "Created role should not be None"
                assert role.id is not None, "Created role should have an ID"
                
                role_id = role.id
                
                # READ: Retrieve the created role
                retrieved_role = RBACService.get_role(role_id)
                
                assert retrieved_role is not None, "Should be able to retrieve created role"
                assert retrieved_role.name == name, "Retrieved name should match"
                assert retrieved_role.description == description, "Retrieved description should match"
                assert retrieved_role.is_deleted is False, "Role should not be deleted"
                
                # UPDATE: Update the role's description
                new_description = f"Updated {description}"
                success, error = RBACService.update_role(
                    role_id=role_id,
                    description=new_description
                )
                
                assert success is True, f"Role update should succeed, but got error: {error}"
                assert error is None, "Update should not return an error"
                
                # READ after UPDATE: Verify the update
                updated_role = RBACService.get_role(role_id)
                
                assert updated_role is not None, "Should be able to retrieve updated role"
                assert updated_role.description == new_description, "Description should be updated"
                assert updated_role.name == name, "Name should remain unchanged"
                
                # SOFT DELETE: Delete the role
                success, error = RBACService.delete_role(role_id)
                
                assert success is True, f"Role deletion should succeed, but got error: {error}"
                assert error is None, "Deletion should not return an error"
                
                # READ after DELETE: Verify the role is not returned
                deleted_role = RBACService.get_role(role_id)
                
                assert deleted_role is None, "Soft-deleted role should not be returned by get_role"
                
                # Verify the role still exists in database but is marked as deleted
                db_role = Role.query.filter_by(id=role_id).first()
                assert db_role is not None, "Role should still exist in database"
                assert db_role.is_deleted is True, "Role should be marked as deleted"
                
            finally:
                # Clean up: hard delete the test role
                test_role = Role.query.filter_by(name=name).first()
                if test_role:
                    db.session.delete(test_role)
                    db.session.commit()
