"""
Property-based tests for Audit Log System.

Tests properties 18 and 19:
- Property 18: CUD operations generate logs
- Property 19: Logs contain required fields

Requirements: 4.1, 4.2
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime
from app.admin.services.audit_service import AuditService
from app.admin.models.audit_log import AuditLog
from app.extensions import db


# Strategy for generating valid operation types
operation_strategy = st.sampled_from(['create', 'update', 'delete', 'read'])

# Strategy for generating valid resource types
resource_type_strategy = st.sampled_from([
    'user', 'role', 'permission', 'dictionary', 
    'mbti_question', 'tarot_card', 'bazi_content'
])

# Strategy for generating valid status
status_strategy = st.sampled_from(['success', 'failure'])


@pytest.mark.usefixtures('app', 'db')
class TestAuditLogProperties:
    """
    Property-based tests for audit log system.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=st.integers(min_value=1, max_value=10000),
        username=st.text(min_size=1, max_size=80, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'), 
            min_codepoint=65, max_codepoint=122
        )),
        operation=operation_strategy,
        resource_type=resource_type_strategy,
        resource_id=st.one_of(st.none(), st.integers(min_value=1).map(str)),
        status=status_strategy
    )
    def test_property_18_cud_operations_generate_logs(
        self, app, db, user_id, username, operation, resource_type, resource_id, status
    ):
        """
        Property 18: CUD operations generate logs
        
        For any CUD (Create/Update/Delete) operation performed by an admin,
        the audit service should generate a corresponding log record.
        
        Feature: astryx-admin-system, Property 18: CUD操作生成日志
        Validates: Requirements 4.1
        """
        with app.app_context():
            # Filter to only CUD operations
            if operation not in ['create', 'update', 'delete']:
                return
            
            # Get initial log count
            initial_count = AuditLog.query.count()
            
            # Log the operation
            AuditService.log(
                user_id=user_id,
                username=username,
                operation=operation,
                resource_type=resource_type,
                resource_id=resource_id,
                status=status
            )
            
            # Verify a new log was created
            final_count = AuditLog.query.count()
            assert final_count == initial_count + 1, \
                f"Expected log count to increase by 1, but got {final_count - initial_count}"
            
            # Verify the log contains the correct information
            log = AuditLog.query.order_by(AuditLog.id.desc()).first()
            assert log is not None
            assert log.user_id == user_id
            assert log.username == username
            assert log.operation == operation
            assert log.resource_type == resource_type
            assert log.status == status
            
            if resource_id:
                assert log.resource_id == resource_id
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        user_id=st.integers(min_value=1, max_value=10000),
        username=st.text(min_size=1, max_size=80, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            min_codepoint=65, max_codepoint=122
        )),
        operation=operation_strategy,
        resource_type=resource_type_strategy,
        status=status_strategy
    )
    def test_property_19_logs_contain_required_fields(
        self, app, db, user_id, username, operation, resource_type, status
    ):
        """
        Property 19: Logs contain required fields
        
        For any audit log record, it should contain all required fields:
        - timestamp (created_at)
        - operation person (user_id, username)
        - operation type (operation)
        - target resource (resource_type)
        - operation result (status)
        
        Feature: astryx-admin-system, Property 19: 日志包含必需字段
        Validates: Requirements 4.2
        """
        with app.app_context():
            # Log the operation
            AuditService.log(
                user_id=user_id,
                username=username,
                operation=operation,
                resource_type=resource_type,
                status=status
            )
            
            # Retrieve the log
            log = AuditLog.query.order_by(AuditLog.id.desc()).first()
            
            # Verify all required fields are present and not None
            assert log is not None, "Log should be created"
            
            # Timestamp
            assert log.created_at is not None, "created_at should not be None"
            assert isinstance(log.created_at, datetime), "created_at should be a datetime"
            
            # Operation person
            assert log.user_id is not None, "user_id should not be None"
            assert log.user_id == user_id, "user_id should match"
            assert log.username is not None, "username should not be None"
            assert log.username == username, "username should match"
            
            # Operation type
            assert log.operation is not None, "operation should not be None"
            assert log.operation == operation, "operation should match"
            
            # Target resource
            assert log.resource_type is not None, "resource_type should not be None"
            assert log.resource_type == resource_type, "resource_type should match"
            
            # Operation result
            assert log.status is not None, "status should not be None"
            assert log.status == status, "status should match"
            assert log.status in ['success', 'failure'], "status should be success or failure"
