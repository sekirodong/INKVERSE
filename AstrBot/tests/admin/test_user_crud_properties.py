"""
Property-based tests for User CRUD operations.

Tests property 6:
- Property 6: User CRUD roundtrip consistency

Requirements: 2.1
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.rbac_service import RBACService
from app.admin.models.admin_user import AdminUser
from app.extensions import db


@pytest.mark.usefixtures('app')
class TestUserCRUDProperties:
    """
    Property-based tests for user CRUD operations.
    """
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        password=st.text(min_size=6, max_size=20),
        email_local=st.text(min_size=3, max_size=15, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        ))
    )
    def test_property_6_user_crud_roundtrip(
        self, app, username, password, email_local
    ):
        """
        Property 6: User CRUD roundtrip consistency
        
        For any admin user, after creation it should be readable,
        after update it should reflect changes, and after soft delete
        it should not be returned by queries.
        
        Feature: astryx-admin-system, Property 6: 用户CRUD往返一致性
        Validates: Requirements 2.1
        """
        with app.app_context():
            email = f"{email_local}@test.com"
            
            # Clean up any existing user with this username or email
            existing_user = AdminUser.query.filter(
                (AdminUser.username == username) | (AdminUser.email == email)
            ).first()
            if existing_user:
                db.session.delete(existing_user)
                db.session.commit()
            
            try:
                # CREATE: Create a new user
                user, error = RBACService.create_user(
                    username=username,
                    password=password,
                    email=email
                )
                
                assert error is None, f"User creation should succeed, but got error: {error}"
                assert user is not None, "Created user should not be None"
                assert user.id is not None, "Created user should have an ID"
                
                user_id = user.id
                
                # READ: Retrieve the created user
                retrieved_user = RBACService.get_user(user_id)
                
                assert retrieved_user is not None, "Should be able to retrieve created user"
                assert retrieved_user.username == username, "Retrieved username should match"
                assert retrieved_user.email == email, "Retrieved email should match"
                assert retrieved_user.is_active is True, "User should be active by default"
                assert retrieved_user.is_deleted is False, "User should not be deleted"
                
                # UPDATE: Update the user's email
                new_email = f"updated_{email_local}@test.com"
                success, error = RBACService.update_user(
                    user_id=user_id,
                    email=new_email
                )
                
                assert success is True, f"User update should succeed, but got error: {error}"
                assert error is None, "Update should not return an error"
                
                # READ after UPDATE: Verify the update
                updated_user = RBACService.get_user(user_id)
                
                assert updated_user is not None, "Should be able to retrieve updated user"
                assert updated_user.email == new_email, "Email should be updated"
                assert updated_user.username == username, "Username should remain unchanged"
                
                # SOFT DELETE: Delete the user
                success, error = RBACService.delete_user(user_id)
                
                assert success is True, f"User deletion should succeed, but got error: {error}"
                assert error is None, "Deletion should not return an error"
                
                # READ after DELETE: Verify the user is not returned
                deleted_user = RBACService.get_user(user_id)
                
                assert deleted_user is None, "Soft-deleted user should not be returned by get_user"
                
                # Verify the user still exists in database but is marked as deleted
                db_user = AdminUser.query.filter_by(id=user_id).first()
                assert db_user is not None, "User should still exist in database"
                assert db_user.is_deleted is True, "User should be marked as deleted"
                
            finally:
                # Clean up: hard delete the test user
                test_user = AdminUser.query.filter(
                    (AdminUser.username == username) | 
                    (AdminUser.email == email) |
                    (AdminUser.email == f"updated_{email_local}@test.com")
                ).first()
                if test_user:
                    db.session.delete(test_user)
                    db.session.commit()
