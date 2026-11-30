"""
API 属性测试
使用 hypothesis 进行属性测试，验证 API 的通用正确性
Requirements: 6.2, 8.2, 8.3, 8.4
"""
import pytest
from hypothesis import given, strategies as st, settings
from app import create_app
from app.extensions import db as _db


@pytest.fixture(scope='module')
def app():
    """Create application for testing"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope='module')
def db_session(app):
    """Create database session for each test"""
    with app.app_context():
        yield _db.session


# **Feature: optimization-and-separation, Property 1: API JSON Response Format**
@settings(max_examples=100, deadline=None)
@given(
    endpoint=st.sampled_from([
        '/auth/captcha',
        '/auth/verify',
        '/status',
        '/health'
    ])
)
def test_api_returns_json_format(client, endpoint):
    """
    Property 1: API JSON Response Format
    **Validates: Requirements 6.2**
    
    For any API endpoint (excluding callbacks), the response should have 
    JSON content-type and parseable JSON body with 'ok' field.
    """
    response = client.get(endpoint)
    
    # Verify JSON content-type
    assert 'application/json' in response.content_type, \
        f"Expected JSON content-type, got {response.content_type}"
    
    # Verify parseable JSON
    try:
        data = response.get_json()
        assert data is not None, "Response body should be parseable JSON"
    except Exception as e:
        pytest.fail(f"Failed to parse JSON response: {e}")
    
    # Verify 'ok' field exists (except for /health which uses 'status')
    if endpoint == '/health':
        assert 'status' in data, "Health endpoint should contain 'status' field"
    else:
        assert 'ok' in data, "Response should contain 'ok' field"
        assert isinstance(data['ok'], bool), "'ok' field should be boolean"


# **Feature: optimization-and-separation, Property 1: API JSON Response Format**
@settings(max_examples=100, deadline=None)
@given(
    endpoint_data=st.sampled_from([
        ('/auth/send-code', {'email': 'test@example.com'}),
        ('/auth/register', {'email': 'test@example.com', 'password': 'test123', 'username': 'test', 'email_code': '123456'}),
        ('/auth/login', {'email': 'test@example.com', 'password': 'test123'}),
    ])
)
def test_api_post_returns_json_format(client, endpoint_data):
    """
    Property 1: API JSON Response Format (POST endpoints)
    **Validates: Requirements 6.2**
    
    For any API POST endpoint, the response should have JSON content-type
    and parseable JSON body with 'ok' field.
    """
    endpoint, data = endpoint_data
    response = client.post(endpoint, json=data)
    
    # Verify JSON content-type
    assert 'application/json' in response.content_type, \
        f"Expected JSON content-type, got {response.content_type}"
    
    # Verify parseable JSON
    try:
        response_data = response.get_json()
        assert response_data is not None, "Response body should be parseable JSON"
    except Exception as e:
        pytest.fail(f"Failed to parse JSON response: {e}")
    
    # Verify 'ok' field exists
    assert 'ok' in response_data, "Response should contain 'ok' field"
    assert isinstance(response_data['ok'], bool), "'ok' field should be boolean"



# **Feature: optimization-and-separation, Property 2: Unified API Response Structure**
@settings(max_examples=100, deadline=None)
@given(
    success=st.booleans(),
    data=st.one_of(
        st.none(),
        st.dictionaries(st.text(min_size=1, max_size=10), st.text(max_size=50), max_size=5)
    ),
    message=st.one_of(st.none(), st.text(min_size=1, max_size=100))
)
def test_unified_response_structure(app, success, data, message):
    """
    Property 2: Unified API Response Structure
    **Validates: Requirements 8.2**
    
    For any API response, it should follow the unified format:
    - Success responses contain 'ok': True and optionally 'data' or 'message'
    - Error responses contain 'ok': False and 'error'
    """
    from app.utils.response import make_success_response, make_error_response
    
    with app.app_context():
        if success:
            # Test success response
            response_tuple = make_success_response(data=data, message=message)
            response_json = response_tuple[0].get_json()
            
            assert response_json['ok'] is True, "Success response should have 'ok': True"
            
            # If data is provided, it should be in the response
            if data is not None:
                assert 'data' in response_json, "Success response with data should contain 'data' field"
                assert response_json['data'] == data, "Data should match input"
            
            # If message is provided, it should be in the response
            if message is not None:
                assert 'message' in response_json, "Success response with message should contain 'message' field"
                assert response_json['message'] == message, "Message should match input"
        else:
            # Test error response
            error_message = "Test error message"
            response_tuple = make_error_response(error_message)
            response_json = response_tuple[0].get_json()
            
            assert response_json['ok'] is False, "Error response should have 'ok': False"
            assert 'error' in response_json, "Error response should contain 'error' field"
            assert response_json['error'] == error_message, "Error message should match input"



# **Feature: optimization-and-separation, Property 3: Error Response HTTP Status Codes**
@settings(max_examples=100, deadline=None)
@given(
    error_scenario=st.sampled_from([
        ('bad_request', '/auth/login', {}, 400),  # Missing required fields
        ('unauthorized', '/auth/me', None, 401),  # No token
        ('unauthorized', '/api/conversation/list', None, 401),  # No token
    ])
)
def test_error_status_codes(client, error_scenario):
    """
    Property 3: Error Response HTTP Status Codes
    **Validates: Requirements 8.3**
    
    For any error response, the status code should be 4xx or 5xx
    and contain an 'error' field.
    """
    error_type, endpoint, data, expected_status = error_scenario
    
    if data is None:
        # GET request without authentication
        response = client.get(endpoint)
    else:
        # POST request with invalid data
        response = client.post(endpoint, json=data)
    
    # Verify status code is 4xx or 5xx
    assert 400 <= response.status_code < 600, \
        f"Error response should have 4xx or 5xx status code, got {response.status_code}"
    
    # Verify expected status code
    assert response.status_code == expected_status, \
        f"Expected status code {expected_status}, got {response.status_code}"
    
    # Verify error field exists
    data = response.get_json()
    assert data is not None, "Error response should have JSON body"
    assert 'error' in data or 'ok' in data, "Error response should contain 'error' or 'ok' field"
    
    # If 'ok' field exists, it should be False
    if 'ok' in data:
        assert data['ok'] is False, "Error response should have 'ok': False"



# **Feature: optimization-and-separation, Property 4: Input Validation**
@settings(max_examples=100, deadline=None)
@given(
    invalid_input=st.sampled_from([
        # Invalid email formats
        ('/auth/send-code', {'email': ''}),
        ('/auth/send-code', {'email': 'not-an-email'}),
        ('/auth/send-code', {'email': '@example.com'}),
        ('/auth/send-code', {'email': 'test@'}),
        # Missing required fields
        ('/auth/login', {}),
        ('/auth/login', {'email': 'test@example.com'}),  # Missing password
        ('/auth/login', {'password': 'test123'}),  # Missing email
        ('/auth/register', {'email': 'test@example.com'}),  # Missing other fields
        # Invalid content type (not JSON)
        ('/auth/login', None),  # Will send as form data
    ])
)
def test_input_validation(client, invalid_input):
    """
    Property 4: Input Validation
    **Validates: Requirements 8.4**
    
    For any invalid input, the API should reject with 400 status code
    and an error message.
    """
    endpoint, data = invalid_input
    
    if data is None:
        # Test with non-JSON content type
        response = client.post(endpoint, data='not json')
    else:
        response = client.post(endpoint, json=data)
    
    # Verify status code is 400 (Bad Request)
    assert response.status_code == 400, \
        f"Invalid input should return 400 status code, got {response.status_code}"
    
    # Verify response has JSON body
    response_data = response.get_json()
    assert response_data is not None, "Error response should have JSON body"
    
    # Verify 'ok' field is False
    assert 'ok' in response_data, "Response should contain 'ok' field"
    assert response_data['ok'] is False, "Error response should have 'ok': False"
    
    # Verify error message exists
    assert 'error' in response_data, "Error response should contain 'error' field"
    assert isinstance(response_data['error'], str), "Error message should be a string"
    assert len(response_data['error']) > 0, "Error message should not be empty"
