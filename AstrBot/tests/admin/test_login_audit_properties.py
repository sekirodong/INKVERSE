"""
Property-based tests for Login Audit Logging.

Tests property 5:
- Property 5: Login operations record audit logs

Requirements: 1.7
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.services.admin_auth_service import AdminAuthService
from app.admin.services.audit_service import AuditService
from app.admin.models.audit_log import AuditLog
from app.admin.models.admin_user import AdminUser
from app.extensions import db
from werkzeug.security import generate_password_hash
from flask import Flask


@pytest.mark.usefixtures('app')
class TestLoginAuditProperties:
    """
    Property-based tests for login audit logging.
    """
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        username=st.text(min_size=3, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        password=st.text(min_size=6, max_size=20)
    )
    def test_property_5_login_operations_record_audit_logs(
        self, app, username, password
    ):
        """
        Property 5: Login operations record audit logs
        
        For any admin login operation (success or failure), the audit service
        should record a log containing timestamp, IP address, and result.
        
        Feature: astryx-admin-system, Property 5: 登录操作记录审计日志
        Validates: Requirements 1.7
        """
        with app.app_context():
            # Use test request context to provide Flask request object
            with app.test_request_context(
                '/api/admin/auth/login',
                method='POST',
                headers={'User-Agent': 'Test Client'},
                environ_base={'REMOTE_ADDR': '127.0.0.1'}
            ):
                # Clean up any existing user with this username
                existing_user = AdminUser.query.filter_by(username=username).first()
                if existing_user:
                    db.session.delete(existing_user)
                    db.session.commit()
                
                # Create a test user
                user = AdminUser(
                    username=username,
                    password_hash=generate_password_hash(password),
                    email=f"{username}@test.com",
                    is_active=True
                )
                db.session.add(user)
                db.session.commit()
                
                try:
                    # Get initial log count
                    initial_count = AuditLog.query.filter_by(
                        operation='login',
                        resource_type='auth'
                    ).count()
                    
                    # Attempt successful login
                    access_token, refresh_token, error = AdminAuthService.login(
                        username=username,
                        password=password
                    )
                    
                    # Verify login was successful
                    assert error is None, f"Login should succeed, but got error: {error}"
                    assert access_token is not None
                    assert refresh_token is not None
                    
                    # Commit the session to ensure audit log is persisted
                    db.session.commit()
                    
                    # Verify audit log was created for successful login
                    final_count = AuditLog.query.filter_by(
                        operation='login',
                        resource_type='auth'
                    ).count()
                    
                    assert final_count > initial_count, \
                        f"Audit log should be created for login operation (initial: {initial_count}, final: {final_count})"
                    
                    # Verify the log contains required information
                    log = AuditLog.query.filter_by(
                        operation='login',
                        resource_type='auth',
                        username=username
                    ).order_by(AuditLog.id.desc()).first()
                    
                    assert log is not None, "Login audit log should exist"
                    assert log.username == username, "Log should contain correct username"
                    assert log.status == 'success', "Log should indicate success"
                    assert log.created_at is not None, "Log should have timestamp"
                    assert log.ip_address == '127.0.0.1', "Log should contain IP address"
                    
                    # Test failed login
                    initial_count = final_count
                    
                    # Attempt login with wrong password
                    access_token, refresh_token, error = AdminAuthService.login(
                        username=username,
                        password="wrong_password"
                    )
                    
                    # Verify login failed
                    assert error is not None, "Login should fail with wrong password"
                    assert access_token is None
                    assert refresh_token is None
                    
                    # Verify audit log was created for failed login
                    final_count = AuditLog.query.filter_by(
                        operation='login',
                        resource_type='auth'
                    ).count()
                    
                    assert final_count > initial_count, \
                        f"Audit log should be created for failed login (initial: {initial_count}, final: {final_count})"
                    
                    # Verify the failed log
                    log = AuditLog.query.filter_by(
                        operation='login',
                        resource_type='auth',
                        username=username,
                        status='failure'
                    ).order_by(AuditLog.id.desc()).first()
                    
                    assert log is not None, "Failed login audit log should exist"
                    assert log.status == 'failure', "Log should indicate failure"
                    assert log.error_message is not None, "Log should contain error message"
                    assert log.ip_address == '127.0.0.1', "Log should contain IP address"
                
                finally:
                    # Clean up: delete the test user and audit logs
                    user = AdminUser.query.filter_by(username=username).first()
                    if user:
                        db.session.delete(user)
                    
                    # Clean up audit logs for this test
                    AuditLog.query.filter_by(username=username).delete()
                    db.session.commit()
