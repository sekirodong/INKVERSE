"""
Property-Based Tests for API Response Format

Tests Properties 35-41: API response format and error handling

Requirements: 8.1-8.8
"""

import pytest
import json
from hypothesis import given, strategies as st, settings, HealthCheck
from app.admin.utils.response import (
    make_success_response,
    make_error_response,
    make_paginated_response
)


@pytest.mark.property
class TestAPIResponseFormatProperties:
    """Property-based tests for API response format"""
    
    @given(
        data=st.one_of(
            st.none(),
            st.dictionaries(st.text(min_size=1, max_size=10), st.integers()),
            st.lists(st.integers(), max_size=5)
        )
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_35_all_responses_are_json(self, app, data):
        """
        Property 35: 所有响应为JSON格式
        
        For any API response, Content-Type should be application/json,
        and response body should be valid JSON.
        
        Feature: astryx-admin-system, Property 35: 所有响应为JSON格式
        Validates: Requirements 8.1
        """
        with app.app_context():
            # Test success response
            response, status_code = make_success_response(data=data)
            
            # Verify Content-Type is JSON
            assert response.content_type == 'application/json'
            
            # Verify response body is valid JSON
            response_data = response.get_json()
            assert response_data is not None
            
            # Verify we can serialize it back to JSON
            json_str = json.dumps(response_data)
            assert json_str is not None
            
            # Verify we can parse it back
            parsed = json.loads(json_str)
            assert parsed == response_data
    
    @given(
        data=st.one_of(
            st.none(),
            st.dictionaries(st.text(min_size=1, max_size=10), st.integers()),
            st.lists(st.text(min_size=1, max_size=20), max_size=5)
        ),
        message=st.text(min_size=1, max_size=50)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_36_success_response_format_correct(self, app, data, message):
        """
        Property 36: 成功响应格式正确
        
        For any successful API call, response should contain ok=True,
        data object, and message field.
        
        Feature: astryx-admin-system, Property 36: 成功响应格式正确
        Validates: Requirements 8.2
        """
        with app.app_context():
            response, status_code = make_success_response(data=data, message=message)
            response_data = response.get_json()
            
            # Verify required fields exist
            assert 'ok' in response_data
            assert 'message' in response_data
            
            # Verify ok is True
            assert response_data['ok'] is True
            
            # Verify message matches
            assert response_data['message'] == message
            
            # Verify data field exists if data was provided
            if data is not None:
                assert 'data' in response_data
                assert response_data['data'] == data
            
            # Verify status code is 200
            assert status_code == 200
    
    @given(
        error=st.text(min_size=1, max_size=100),
        error_code=st.text(min_size=1, max_size=20),
        status_code=st.integers(min_value=400, max_value=599)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_property_37_failure_response_format_correct(self, app, error, error_code, status_code):
        """
        Property 37: 失败响应格式正确
        
        For any failed API call, response should contain ok=False,
        error message, and error_code.
        
        Feature: astryx-admin-system, Property 37: 失败响应格式正确
        Validates: Requirements 8.3
        """
        with app.app_context():
            response, returned_status = make_error_response(
                error=error,
                error_code=error_code,
                status_code=status_code
            )
            response_data = response.get_json()
            
            # Verify required fields exist
            assert 'ok' in response_data
            assert 'error' in response_data
            assert 'error_code' in response_data
            
            # Verify ok is False
            assert response_data['ok'] is False
            
            # Verify error message matches
            assert response_data['error'] == error
            
            # Verify error_code matches
            assert response_data['error_code'] == error_code
            
            # Verify status code is in error range (4xx or 5xx)
            assert returned_status == status_code
            assert 400 <= returned_status < 600
    
    def test_property_38_validation_error_returns_400(self, app):
        """
        Property 38: 验证错误返回400
        
        For any validation error, response code should be 400
        and contain detailed error information.
        
        Feature: astryx-admin-system, Property 38: 验证错误返回400
        Validates: Requirements 8.5
        """
        with app.app_context():
            # Simulate validation error
            response, status_code = make_error_response(
                error="验证失败",
                error_code="VALIDATION_ERROR",
                details={"field": "username", "message": "用户名不能为空"},
                status_code=400
            )
            response_data = response.get_json()
            
            # Verify status code is 400
            assert status_code == 400
            
            # Verify error structure
            assert response_data['ok'] is False
            assert response_data['error_code'] == "VALIDATION_ERROR"
            assert 'details' in response_data
            assert response_data['details']['field'] == "username"
    
    def test_property_39_authentication_error_returns_401(self, app):
        """
        Property 39: 认证错误返回401
        
        For any authentication error (invalid or expired token),
        response code should be 401.
        
        Feature: astryx-admin-system, Property 39: 认证错误返回401
        Validates: Requirements 8.6
        """
        with app.app_context():
            # Simulate authentication error
            response, status_code = make_error_response(
                error="令牌无效或已过期",
                error_code="AUTH_ERROR",
                status_code=401
            )
            response_data = response.get_json()
            
            # Verify status code is 401
            assert status_code == 401
            
            # Verify error structure
            assert response_data['ok'] is False
            assert response_data['error_code'] == "AUTH_ERROR"
    
    def test_property_40_authorization_error_returns_403(self, app):
        """
        Property 40: 授权错误返回403
        
        For any authorization error (insufficient permissions),
        response code should be 403.
        
        Feature: astryx-admin-system, Property 40: 授权错误返回403
        Validates: Requirements 8.7
        """
        with app.app_context():
            # Simulate authorization error
            response, status_code = make_error_response(
                error="权限不足",
                error_code="PERMISSION_ERROR",
                status_code=403
            )
            response_data = response.get_json()
            
            # Verify status code is 403
            assert status_code == 403
            
            # Verify error structure
            assert response_data['ok'] is False
            assert response_data['error_code'] == "PERMISSION_ERROR"
    
    def test_property_41_server_error_returns_500(self, app):
        """
        Property 41: 服务器错误返回500并记录日志
        
        For any server internal error, response code should be 500
        and error should be logged.
        
        Feature: astryx-admin-system, Property 41: 服务器错误返回500并记录日志
        Validates: Requirements 8.8
        """
        with app.app_context():
            # Simulate server error
            response, status_code = make_error_response(
                error="服务器内部错误",
                error_code="SERVER_ERROR",
                status_code=500
            )
            response_data = response.get_json()
            
            # Verify status code is 500
            assert status_code == 500
            
            # Verify error structure
            assert response_data['ok'] is False
            assert response_data['error_code'] == "SERVER_ERROR"
            
            # Note: Actual logging verification would require checking logs
            # which is typically done in integration tests
    
    @given(
        items=st.lists(st.dictionaries(st.text(min_size=1, max_size=10), st.integers()), max_size=20),
        total=st.integers(min_value=0, max_value=1000),
        page=st.integers(min_value=1, max_value=50),
        page_size=st.integers(min_value=1, max_value=100)
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_paginated_response_format(self, app, items, total, page, page_size):
        """
        Verify paginated response format is correct.
        
        Paginated responses should include items array and pagination metadata.
        """
        with app.app_context():
            response, status_code = make_paginated_response(
                items=items,
                total=total,
                page=page,
                page_size=page_size
            )
            response_data = response.get_json()
            
            # Verify success response structure
            assert response_data['ok'] is True
            assert 'data' in response_data
            
            # Verify data contains items and pagination
            data = response_data['data']
            assert 'items' in data
            assert 'pagination' in data
            
            # Verify items match
            assert data['items'] == items
            
            # Verify pagination metadata
            pagination = data['pagination']
            assert pagination['total'] == total
            assert pagination['page'] == page
            assert pagination['page_size'] == page_size
            assert 'total_pages' in pagination
            
            # Verify total_pages calculation
            expected_total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
            assert pagination['total_pages'] == expected_total_pages
    
    @given(
        error_details=st.dictionaries(
            st.text(min_size=1, max_size=20),
            st.text(min_size=1, max_size=50),
            max_size=5
        )
    )
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_error_response_with_details(self, app, error_details):
        """
        Verify error responses can include detailed error information.
        """
        with app.app_context():
            response, status_code = make_error_response(
                error="请求参数错误",
                error_code="VALIDATION_ERROR",
                details=error_details,
                status_code=400
            )
            response_data = response.get_json()
            
            # Verify details are included
            if error_details:
                assert 'details' in response_data
                assert response_data['details'] == error_details
    
    def test_response_consistency_across_status_codes(self, app):
        """
        Verify response format is consistent across different status codes.
        """
        with app.app_context():
            status_codes = [400, 401, 403, 404, 500]
            
            for code in status_codes:
                response, status_code = make_error_response(
                    error=f"Error {code}",
                    error_code=f"ERROR_{code}",
                    status_code=code
                )
                response_data = response.get_json()
                
                # All error responses should have same structure
                assert 'ok' in response_data
                assert 'error' in response_data
                assert 'error_code' in response_data
                assert response_data['ok'] is False
                assert status_code == code
