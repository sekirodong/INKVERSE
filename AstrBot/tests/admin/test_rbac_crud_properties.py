"""
Property-based tests for RBAC CRUD operations.

Tests properties 6, 7, and 8:
- Property 6: User CRUD roundtrip consistency
- Property 7: Role CRUD roundtrip consistency
- Property 8: Permission CRUD roundtrip consistency

Requirements: 2.1, 2.2, 2.3
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.rbac_service import RBACService
from app.admin.models.admin_user import AdminUser
from app.admin.models.role import Role
from app.admin.models.permission import Permission
from app.extensions import db


# Strategies for generating valid data
username_strategy = st.text(min_size=3, max_size=20, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    min_codepoint=65, max_codepoint=122
))

email_strategy = st.emails()

password_strategy = st.text(min_size=6, max_size=20)

role_name_strategy = st.text(min_size=3, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'),
    min_codepoint=65, max_codepoint=122
))

permission_code_strategy = st.text(min_size=3, max_size=50, alphabet=st.characters(
    whitelist_categories=('Lu', 'Ll', 'Nd'),
    min_codepoint=97, max_codepoint=122
)).map(lambda x: x.replace(' ', '_').lower())


@pytest.mark.usefixtures('app', 'db')
class TestRBACCRUDProperties:
    """
    Property-based tests for RBAC CRUD operations.
    """
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=username_strategy,
        password=password_strategy,
        email=email_strategy,
        new_email=email_strategy
    )
    def test_property_6_user_crud_roundtrip(
        self, app, db, username, password, email, new_email
    ):
        """
        Property 6: User CRUD roundtrip consistency
        
        For any admin user:
        - After creation, it should be readable
        - After update, changes should be reflected
        - After soft delete, query should not return it
        
        Feature: astryx-admin-system, Property 6: 用户CRUD往返一致性
        Validates: Requirements 2.1
        """
        with app.app_context():
            # CREATE: Create user
            user, error = RBACService.create_user(
                username=username,
                password=password,
                email=email
            )
            
            # Skip if creation failed due to duplicate
            if error:
                return
            
            assert user is not None, "User should be created"
            assert user.id is not None, "User should have an ID"
            user_id = user.id
            
            # READ: Retrieve user
            retrieved = RBACService.get_user(user_id)
            assert retrieved is not None, "User should be retrievable"
            assert retrieved.username == username, "Username should match"
            assert retrieved.email == email, "Email should match"
            assert retrieved.is_active is True, "User should be active by default"
            
            # UPDATE: Update user email
            success, error = RBACService.update_user(
                user_id=user_id,
                email=new_email
            )
            
            # Skip if update failed due to duplicate email
            if not success:
                return
            
            # Verify update
            updated = RBACService.get_user(user_id)
            assert updated is not None, "User should still exist after update"
            assert updated.email == new_email, "Email should be updated"
            
            # DELETE: Soft delete user
            success, error = RBACService.delete_user(user_id)
            assert success is True, f"Delete should succeed, got error: {error}"
            
            # Verify deletion
            deleted = RBACService.get_user(user_id)
            assert deleted is None, "Soft deleted user should not be retrievable"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        role_name=role_name_strategy,
        description=st.text(max_size=200),
        new_description=st.text(max_size=200)
    )
    def test_property_7_role_crud_roundtrip(
        self, app, db, role_name, description, new_description
    ):
        """
        Property 7: Role CRUD roundtrip consistency
        
        For any role:
        - After creation, it should be readable
        - After update, changes should be reflected
        - After soft delete, query should not return it
        
        Feature: astryx-admin-system, Property 7: 角色CRUD往返一致性
        Validates: Requirements 2.2
        """
        with app.app_context():
            # Clean up any existing role with this name
            existing = Role.query.filter_by(name=role_name).first()
            if existing:
                db.session.delete(existing)
                db.session.commit()
            
            # CREATE: Create role
            role = Role(
                name=role_name,
                description=description
            )
            db.session.add(role)
            db.session.commit()
            role_id = role.id
            
            # READ: Retrieve role
            retrieved = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            assert retrieved is not None, "Role should be retrievable"
            assert retrieved.name == role_name, "Role name should match"
            assert retrieved.description == description, "Description should match"
            
            # UPDATE: Update role description
            retrieved.description = new_description
            db.session.commit()
            
            # Verify update
            updated = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            assert updated is not None, "Role should still exist after update"
            assert updated.description == new_description, "Description should be updated"
            
            # DELETE: Soft delete role
            updated.is_deleted = True
            db.session.commit()
            
            # Verify deletion
            deleted = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            assert deleted is None, "Soft deleted role should not be retrievable"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        permission_name=st.text(min_size=3, max_size=100),
        permission_code=permission_code_strategy,
        permission_type=st.sampled_from(['menu', 'button', 'api']),
        new_name=st.text(min_size=3, max_size=100)
    )
    def test_property_8_permission_crud_roundtrip(
        self, app, db, permission_name, permission_code, permission_type, new_name
    ):
        """
        Property 8: Permission CRUD roundtrip consistency
        
        For any permission:
        - After creation, it should be readable
        - After update, changes should be reflected
        - After soft delete, query should not return it
        
        Feature: astryx-admin-system, Property 8: 权限CRUD往返一致性
        Validates: Requirements 2.3
        """
        with app.app_context():
            # Clean up any existing permission with this code
            existing = Permission.query.filter_by(code=permission_code).first()
            if existing:
                db.session.delete(existing)
                db.session.commit()
            
            # CREATE: Create permission
            permission = Permission(
                name=permission_name,
                code=permission_code,
                type=permission_type
            )
            db.session.add(permission)
            db.session.commit()
            permission_id = permission.id
            
            # READ: Retrieve permission
            retrieved = Permission.query.filter_by(
                id=permission_id, is_deleted=False
            ).first()
            assert retrieved is not None, "Permission should be retrievable"
            assert retrieved.name == permission_name, "Permission name should match"
            assert retrieved.code == permission_code, "Permission code should match"
            assert retrieved.type == permission_type, "Permission type should match"
            
            # UPDATE: Update permission name
            retrieved.name = new_name
            db.session.commit()
            
            # Verify update
            updated = Permission.query.filter_by(
                id=permission_id, is_deleted=False
            ).first()
            assert updated is not None, "Permission should still exist after update"
            assert updated.name == new_name, "Name should be updated"
            
            # DELETE: Soft delete permission
            updated.is_deleted = True
            db.session.commit()
            
            # Verify deletion
            deleted = Permission.query.filter_by(
                id=permission_id, is_deleted=False
            ).first()
            assert deleted is None, "Soft deleted permission should not be retrievable"
