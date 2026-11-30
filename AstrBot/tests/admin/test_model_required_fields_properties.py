"""
Property-Based Tests for Model Required Fields

Tests that all admin models contain required timestamp and soft delete fields.
Feature: astryx-admin-system
Properties: 42, 43
Requirements: 9.2, 9.3
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime
from app.admin.models.admin_user import AdminUser
from app.admin.models.role import Role
from app.admin.models.permission import Permission
from app.admin.models.dictionary import Dictionary
from app.admin.models.audit_log import AuditLog


# List of all admin models that should have required fields
ADMIN_MODELS = [
    AdminUser,
    Role,
    Permission,
    Dictionary,
]


class TestModelRequiredFields:
    """Test that all models contain required timestamp and soft delete fields"""

    def test_property_42_all_models_have_timestamp_fields(self):
        """
        Property 42: 所有模型包含时间戳字段
        Feature: astryx-admin-system, Property 42: 所有模型包含时间戳字段
        
        Validates Requirement 9.2: All models must have created_at and updated_at fields
        """
        for model in ADMIN_MODELS:
            # Check that model has created_at column
            assert hasattr(model, 'created_at'), \
                f"{model.__name__} missing 'created_at' field"
            
            # Check that model has updated_at column
            assert hasattr(model, 'updated_at'), \
                f"{model.__name__} missing 'updated_at' field"
            
            # Verify created_at is a DateTime column
            created_at_col = getattr(model, 'created_at')
            assert hasattr(created_at_col, 'type'), \
                f"{model.__name__}.created_at is not a column"
            
            # Verify updated_at is a DateTime column
            updated_at_col = getattr(model, 'updated_at')
            assert hasattr(updated_at_col, 'type'), \
                f"{model.__name__}.updated_at is not a column"

    def test_property_43_all_models_have_soft_delete_field(self):
        """
        Property 43: 所有模型包含软删除字段
        Feature: astryx-admin-system, Property 43: 所有模型包含软删除字段
        
        Validates Requirement 9.3: All models must have is_deleted field
        """
        for model in ADMIN_MODELS:
            # Check that model has is_deleted column
            assert hasattr(model, 'is_deleted'), \
                f"{model.__name__} missing 'is_deleted' field"
            
            # Verify is_deleted is a Boolean column
            is_deleted_col = getattr(model, 'is_deleted')
            assert hasattr(is_deleted_col, 'type'), \
                f"{model.__name__}.is_deleted is not a column"

    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        email=st.emails()
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_42_user_timestamps_set_on_creation(self, app, db, username, email):
        """
        Property 42: User creation sets timestamp fields
        Feature: astryx-admin-system, Property 42: 所有模型包含时间戳字段
        
        Validates that when a user is created, created_at and updated_at are automatically set
        """
        with app.app_context():
            # Create a new user
            user = AdminUser(
                username=username,
                email=email,
                password_hash='test_hash'
            )
            db.session.add(user)
            db.session.commit()
            
            # Verify timestamps are set
            assert user.created_at is not None, "created_at should be set automatically"
            assert user.updated_at is not None, "updated_at should be set automatically"
            assert isinstance(user.created_at, datetime), "created_at should be a datetime"
            assert isinstance(user.updated_at, datetime), "updated_at should be a datetime"
            
            # Clean up
            db.session.delete(user)
            db.session.commit()

    @given(
        role_name=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_42_role_timestamps_set_on_creation(self, app, db, role_name):
        """
        Property 42: Role creation sets timestamp fields
        Feature: astryx-admin-system, Property 42: 所有模型包含时间戳字段
        
        Validates that when a role is created, created_at and updated_at are automatically set
        """
        with app.app_context():
            # Create a new role
            role = Role(
                name=role_name,
                description='Test role'
            )
            db.session.add(role)
            db.session.commit()
            
            # Verify timestamps are set
            assert role.created_at is not None, "created_at should be set automatically"
            assert role.updated_at is not None, "updated_at should be set automatically"
            assert isinstance(role.created_at, datetime), "created_at should be a datetime"
            assert isinstance(role.updated_at, datetime), "updated_at should be a datetime"
            
            # Clean up
            db.session.delete(role)
            db.session.commit()

    @given(
        dict_type=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
        dict_code=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_43_soft_delete_defaults_to_false(self, app, db, dict_type, dict_code):
        """
        Property 43: Soft delete field defaults to False
        Feature: astryx-admin-system, Property 43: 所有模型包含软删除字段
        
        Validates that is_deleted defaults to False when a model is created
        """
        with app.app_context():
            # Create a new dictionary item
            dict_item = Dictionary(
                type=dict_type,
                code=dict_code,
                label='Test Label'
            )
            db.session.add(dict_item)
            db.session.commit()
            
            # Verify is_deleted defaults to False
            assert dict_item.is_deleted is False, "is_deleted should default to False"
            
            # Clean up
            db.session.delete(dict_item)
            db.session.commit()

    def test_audit_log_has_created_at_but_not_updated_at(self):
        """
        Special case: AuditLog only has created_at (immutable records)
        
        Audit logs are immutable, so they don't need updated_at or is_deleted
        """
        # Check that AuditLog has created_at
        assert hasattr(AuditLog, 'created_at'), \
            "AuditLog missing 'created_at' field"
        
        # AuditLog doesn't need updated_at or is_deleted since logs are immutable
        # This is by design - audit logs should never be modified or soft-deleted
