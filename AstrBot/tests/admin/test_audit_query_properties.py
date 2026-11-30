"""
Property-based tests for Audit Log Query System.

Tests properties 20, 21, and 22:
- Property 20: Log query filtering correctness
- Property 21: Log pagination correctness
- Property 22: Logs ordered by time descending

Requirements: 4.4, 4.5, 4.6
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import datetime, timedelta
from app.admin.services.audit_service import AuditService
from app.admin.models.audit_log import AuditLog
from app.extensions import db


# Strategy for generating valid operation types
operation_strategy = st.sampled_from(['create', 'update', 'delete', 'read'])

# Strategy for generating valid resource types
resource_type_strategy = st.sampled_from([
    'user', 'role', 'permission', 'dictionary'
])


@pytest.mark.usefixtures('app', 'db')
class TestAuditQueryProperties:
    """
    Property-based tests for audit log query system.
    """
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        filter_user_id=st.integers(min_value=1, max_value=100),
        filter_operation=operation_strategy,
        filter_resource_type=resource_type_strategy,
        num_logs=st.integers(min_value=5, max_value=20)
    )
    def test_property_20_query_filtering_correctness(
        self, app, db, filter_user_id, filter_operation, filter_resource_type, num_logs
    ):
        """
        Property 20: Log query filtering correctness
        
        For any log query conditions (time range, operation person, operation type),
        all returned logs should satisfy the query conditions.
        
        Feature: astryx-admin-system, Property 20: 日志查询过滤正确性
        Validates: Requirements 4.4
        """
        with app.app_context():
            # Create multiple logs with different attributes
            for i in range(num_logs):
                user_id = filter_user_id if i % 2 == 0 else filter_user_id + 1
                operation = filter_operation if i % 3 == 0 else 'read'
                resource_type = filter_resource_type if i % 4 == 0 else 'other'
                
                AuditService.log(
                    user_id=user_id,
                    username=f"user_{user_id}",
                    operation=operation,
                    resource_type=resource_type,
                    status='success'
                )
            
            # Query with user_id filter
            logs, total = AuditService.query(user_id=filter_user_id)
            for log in logs:
                assert log.user_id == filter_user_id, \
                    f"Expected user_id {filter_user_id}, got {log.user_id}"
            
            # Query with operation filter
            logs, total = AuditService.query(operation=filter_operation)
            for log in logs:
                assert log.operation == filter_operation, \
                    f"Expected operation {filter_operation}, got {log.operation}"
            
            # Query with resource_type filter
            logs, total = AuditService.query(resource_type=filter_resource_type)
            for log in logs:
                assert log.resource_type == filter_resource_type, \
                    f"Expected resource_type {filter_resource_type}, got {log.resource_type}"
            
            # Query with combined filters
            logs, total = AuditService.query(
                user_id=filter_user_id,
                operation=filter_operation,
                resource_type=filter_resource_type
            )
            for log in logs:
                assert log.user_id == filter_user_id
                assert log.operation == filter_operation
                assert log.resource_type == filter_resource_type
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        num_logs=st.integers(min_value=10, max_value=30),
        page_size=st.integers(min_value=5, max_value=15),
        page=st.integers(min_value=1, max_value=3)
    )
    def test_property_21_pagination_correctness(
        self, app, db, num_logs, page_size, page
    ):
        """
        Property 21: Log pagination correctness
        
        For any pagination parameters (page, page_size), the returned log count
        should not exceed page_size, and the total count should be correct.
        
        Feature: astryx-admin-system, Property 21: 日志分页正确性
        Validates: Requirements 4.5
        """
        with app.app_context():
            # Get initial count
            initial_count = AuditLog.query.count()
            
            # Create multiple logs
            for i in range(num_logs):
                AuditService.log(
                    user_id=1,
                    username="test_user",
                    operation='create',
                    resource_type='test',
                    status='success'
                )
            
            # Query with pagination
            logs, total = AuditService.query(page=page, page_size=page_size)
            
            # Verify total count is correct (should be initial + num_logs)
            expected_total = initial_count + num_logs
            assert total == expected_total, \
                f"Expected total {expected_total}, got {total}"
            
            # Verify returned log count does not exceed page_size
            assert len(logs) <= page_size, \
                f"Expected at most {page_size} logs, got {len(logs)}"
            
            # Verify returned log count is correct for the page
            expected_count = min(page_size, max(0, expected_total - (page - 1) * page_size))
            assert len(logs) == expected_count, \
                f"Expected {expected_count} logs on page {page}, got {len(logs)}"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        num_logs=st.integers(min_value=5, max_value=20)
    )
    def test_property_22_logs_ordered_by_time_descending(
        self, app, db, num_logs
    ):
        """
        Property 22: Logs ordered by time descending
        
        For any log query result, the returned log list should be ordered
        by created_at field in descending order (most recent first).
        
        Feature: astryx-admin-system, Property 22: 日志按时间倒序
        Validates: Requirements 4.6
        """
        with app.app_context():
            # Create multiple logs with slight time differences
            created_times = []
            for i in range(num_logs):
                AuditService.log(
                    user_id=1,
                    username="test_user",
                    operation='create',
                    resource_type='test',
                    status='success'
                )
                # Get the created time
                log = AuditLog.query.order_by(AuditLog.id.desc()).first()
                created_times.append(log.created_at)
            
            # Query all logs
            logs, total = AuditService.query(page=1, page_size=num_logs)
            
            # Verify logs are ordered by created_at descending
            for i in range(len(logs) - 1):
                assert logs[i].created_at >= logs[i + 1].created_at, \
                    f"Logs not in descending order: {logs[i].created_at} < {logs[i + 1].created_at}"
    
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    @given(
        num_logs=st.integers(min_value=10, max_value=20),
        hours_offset=st.integers(min_value=1, max_value=48)
    )
    def test_property_20_time_range_filtering(
        self, app, db, num_logs, hours_offset
    ):
        """
        Property 20 (extended): Time range filtering correctness
        
        For any time range filter, all returned logs should have created_at
        within the specified range.
        
        Feature: astryx-admin-system, Property 20: 日志查询过滤正确性
        Validates: Requirements 4.4
        """
        with app.app_context():
            # Create logs with different timestamps
            base_time = datetime.utcnow()
            
            for i in range(num_logs):
                # Create logs at different times
                AuditService.log(
                    user_id=1,
                    username="test_user",
                    operation='create',
                    resource_type='test',
                    status='success'
                )
            
            # Define time range
            start_time = base_time - timedelta(hours=hours_offset)
            end_time = base_time + timedelta(hours=1)
            
            # Query with time range
            logs, total = AuditService.query(
                start_time=start_time,
                end_time=end_time
            )
            
            # Verify all logs are within the time range
            for log in logs:
                assert log.created_at >= start_time, \
                    f"Log created_at {log.created_at} is before start_time {start_time}"
                assert log.created_at <= end_time, \
                    f"Log created_at {log.created_at} is after end_time {end_time}"
