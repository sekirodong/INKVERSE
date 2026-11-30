"""
Property-based tests for RBAC associations and permission checking.

Tests properties 9, 10, and 11:
- Property 9: Role-permission association is queryable
- Property 10: User-role association is queryable
- Property 11: Permission verification correctness

Requirements: 2.4, 2.5, 2.6
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck, assume
from app.admin.services.rbac_service import RBACService
from app.admin.models.admin_user import AdminUser
from app.admin.models.role import Role
from app.admin.models.permission import Permission
from app.extensions import db


@pytest.mark.usefixtures('app')
class TestRBACAssociationProperties:
    """
    Property-based tests for RBAC associations and permission checking.
    """
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        role_suffix=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        perm_suffix=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        ))
    )
    def test_property_9_role_permission_association_queryable(
        self, app, role_suffix, perm_suffix
    ):
        """
        Property 9: Role-permission association is queryable
        
        For any role and permission assignment operation, after assignment,
        querying the role should include that permission.
        
        Feature: astryx-admin-system, Property 9: 角色权限关联可查询
        Validates: Requirements 2.4
        """
        with app.app_context():
            role_name = f"TestRole{role_suffix}"
            permission_code = f"test:perm:{perm_suffix}"
            
            # Clean up existing data
            existing_role = Role.query.filter_by(name=role_name).first()
            if existing_role:
                db.session.delete(existing_role)
            existing_perm = Permission.query.filter_by(code=permission_code).first()
            if existing_perm:
                db.session.delete(existing_perm)
            db.session.commit()
            
            try:
                # Create role
                role, error = RBACService.create_role(name=role_name, description="Test role")
                assert error is None, f"Role creation failed: {error}"
                role_id = role.id
                
                # Create permission
                permission, error = RBACService.create_permission(
                    name=f"Test Permission {perm_suffix}",
                    code=permission_code,
                    perm_type='api'
                )
                assert error is None, f"Permission creation failed: {error}"
                permission_id = permission.id
                
                # Assign permission to role
                success, error = RBACService.assign_permissions(
                    role_id=role_id,
                    permission_ids=[permission_id]
                )
                
                assert success is True, f"Permission assignment should succeed, got error: {error}"
                
                # Query role and verify permission is included
                role = Role.query.filter_by(id=role_id, is_deleted=False).first()
                assert role is not None, "Role should exist"
                
                permission_codes = [p.code for p in role.permissions if not p.is_deleted]
                assert permission_code in permission_codes, \
                    f"Permission {permission_code} should be in role's permissions"
                    
            finally:
                # Clean up
                test_role = Role.query.filter_by(name=role_name).first()
                if test_role:
                    db.session.delete(test_role)
                test_perm = Permission.query.filter_by(code=permission_code).first()
                if test_perm:
                    db.session.delete(test_perm)
                db.session.commit()
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        role_suffix=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        ))
    )
    def test_property_10_user_role_association_queryable(
        self, app, username, role_suffix
    ):
        """
        Property 10: User-role association is queryable
        
        For any user and role assignment operation, after assignment,
        querying the user should include that role.
        
        Feature: astryx-admin-system, Property 10: 用户角色关联可查询
        Validates: Requirements 2.5
        """
        with app.app_context():
            role_name = f"TestRole{role_suffix}"
            email = f"{username}@test.com"
            
            # Clean up existing data
            existing_user = AdminUser.query.filter(
                (AdminUser.username == username) | (AdminUser.email == email)
            ).first()
            if existing_user:
                db.session.delete(existing_user)
            existing_role = Role.query.filter_by(name=role_name).first()
            if existing_role:
                db.session.delete(existing_role)
            db.session.commit()
            
            try:
                # Create role
                role, error = RBACService.create_role(name=role_name, description="Test role")
                assert error is None, f"Role creation failed: {error}"
                role_id = role.id
                
                # Create user
                user, error = RBACService.create_user(
                    username=username,
                    password="testpass123",
                    email=email
                )
                
                assert error is None, f"User creation failed: {error}"
                assert user is not None, "User should be created"
                user_id = user.id
                
                # Assign role to user
                success, error = RBACService.assign_roles(
                    user_id=user_id,
                    role_ids=[role_id]
                )
                
                assert success is True, f"Role assignment should succeed, got error: {error}"
                
                # Query user and verify role is included
                user = AdminUser.query.filter_by(id=user_id, is_deleted=False).first()
                assert user is not None, "User should exist"
                
                role_ids = [r.id for r in user.roles if not r.is_deleted]
                assert role_id in role_ids, \
                    f"Role {role_id} should be in user's roles"
                    
            finally:
                # Clean up
                test_user = AdminUser.query.filter(
                    (AdminUser.username == username) | (AdminUser.email == email)
                ).first()
                if test_user:
                    db.session.delete(test_user)
                test_role = Role.query.filter_by(name=role_name).first()
                if test_role:
                    db.session.delete(test_role)
                db.session.commit()
    
    @settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        role_suffix=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        perm_suffix=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        other_perm_suffix=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        ))
    )
    def test_property_11_permission_verification_correctness(
        self, app, username, role_suffix, perm_suffix, other_perm_suffix
    ):
        """
        Property 11: Permission verification correctness
        
        For any user and permission code:
        - If user's roles contain the permission, check should return True
        - If user's roles don't contain the permission, check should return False
        
        Feature: astryx-admin-system, Property 11: 权限验证正确性
        Validates: Requirements 2.6
        """
        # Ensure the two permission codes are different
        assume(perm_suffix != other_perm_suffix)
        
        with app.app_context():
            role_name = f"TestRole{role_suffix}"
            email = f"{username}@test.com"
            permission_code = f"test:perm:{perm_suffix}"
            other_permission_code = f"test:other:{other_perm_suffix}"
            
            # Clean up existing data
            existing_user = AdminUser.query.filter(
                (AdminUser.username == username) | (AdminUser.email == email)
            ).first()
            if existing_user:
                db.session.delete(existing_user)
            existing_role = Role.query.filter_by(name=role_name).first()
            if existing_role:
                db.session.delete(existing_role)
            existing_perm = Permission.query.filter_by(code=permission_code).first()
            if existing_perm:
                db.session.delete(existing_perm)
            db.session.commit()
            
            try:
                # Create role
                role, error = RBACService.create_role(name=role_name, description="Test role")
                assert error is None, f"Role creation failed: {error}"
                role_id = role.id
                
                # Create permission that will be assigned
                permission, error = RBACService.create_permission(
                    name=f"Test Permission {perm_suffix}",
                    code=permission_code,
                    perm_type='api'
                )
                assert error is None, f"Permission creation failed: {error}"
                permission_id = permission.id
                
                # Assign permission to role
                success, error = RBACService.assign_permissions(
                    role_id=role_id,
                    permission_ids=[permission_id]
                )
                assert success is True, f"Permission assignment should succeed"
                
                # Create user
                user, error = RBACService.create_user(
                    username=username,
                    password="testpass123",
                    email=email
                )
                
                assert error is None, f"User creation failed: {error}"
                user_id = user.id
                
                # Assign role to user
                success, error = RBACService.assign_roles(
                    user_id=user_id,
                    role_ids=[role_id]
                )
                assert success is True, f"Role assignment should succeed"
                
                # Check permission that user HAS
                has_permission = RBACService.check_permission(user_id, permission_code)
                assert has_permission is True, \
                    f"User should have permission {permission_code}"
                
                # Check permission that user DOES NOT HAVE
                has_other = RBACService.check_permission(user_id, other_permission_code)
                assert has_other is False, \
                    f"User should not have permission {other_permission_code}"
                    
            finally:
                # Clean up
                test_user = AdminUser.query.filter(
                    (AdminUser.username == username) | (AdminUser.email == email)
                ).first()
                if test_user:
                    db.session.delete(test_user)
                test_role = Role.query.filter_by(name=role_name).first()
                if test_role:
                    db.session.delete(test_role)
                test_perm = Permission.query.filter_by(code=permission_code).first()
                if test_perm:
                    db.session.delete(test_perm)
                db.session.commit()
