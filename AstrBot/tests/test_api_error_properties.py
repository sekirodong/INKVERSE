"""
API错误响应属性测试
使用 hypothesis 进行属性测试，验证 API 错误响应的标准化
Property 11: API错误响应标准化
Validates: Requirements 5.9
"""
import pytest
from hypothesis import given, strategies as st, settings
from app import create_app
from app.extensions import db as _db
from app.models.user import User


@pytest.fixture(scope='module')
def app():
    """Create application for testing"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'test-secret-key'
    
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture(scope='module')
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """Create database session for each test"""
    with app.app_context():
        yield _db.session
        _db.session.rollback()


# **Property 11: API错误响应标准化**
@settings(max_examples=100, deadline=None)
@given(
    error_scenario=st.sampled_from([
        # 网络/请求错误
        ('missing_field', '/auth/login', {'email': 'test@example.com'}, 400),  # 缺少密码
        ('invalid_email', '/auth/send-code', {'email': 'not-an-email'}, 400),  # 无效邮箱
        ('empty_data', '/auth/login', {}, 400),  # 空数据
        
        # 认证错误
        ('unauthorized', '/api/metaphysics/checkin-status', None, 401),  # 未登录
        ('unauthorized', '/api/metaphysics/ink-coins', None, 401),  # 未登录
        
        # 业务逻辑错误
        ('invalid_credentials', '/auth/login', {'email': 'nonexistent@example.com', 'password': 'wrong'}, 401),
        
        # 资源不存在
        ('not_found', '/api/conversation/99999/messages', None, 404),
    ])
)
def test_api_error_response_standardization(client, error_scenario):
    """
    Property 11: API错误响应标准化
    **Validates: Requirements 5.9**
    
    For any failed API request, the response should contain:
    - ok: False
    - error: string (error message)
    - error_code: string (error code)
    - HTTP status code: 4xx or 5xx
    """
    error_type, endpoint, data, expected_status = error_scenario
    
    # 发送请求
    if data is None:
        response = client.get(endpoint)
    else:
        response = client.post(endpoint, json=data)
    
    # 验证HTTP状态码
    assert 400 <= response.status_code < 600, \
        f"Error response should have 4xx or 5xx status code, got {response.status_code}"
    
    # 验证响应是JSON格式
    assert 'application/json' in response.content_type, \
        f"Error response should be JSON, got {response.content_type}"
    
    # 解析响应数据
    response_data = response.get_json()
    assert response_data is not None, "Error response should have JSON body"
    
    # 验证标准错误格式
    assert 'ok' in response_data, "Error response must contain 'ok' field"
    assert response_data['ok'] is False, "Error response should have 'ok': False"
    
    assert 'error' in response_data, "Error response must contain 'error' field"
    assert isinstance(response_data['error'], str), "Error message should be a string"
    assert len(response_data['error']) > 0, "Error message should not be empty"
    
    # 验证error_code字段（可选但推荐）
    if 'error_code' in response_data:
        assert isinstance(response_data['error_code'], str), "Error code should be a string"
        assert len(response_data['error_code']) > 0, "Error code should not be empty"


# **Property 11: API错误响应标准化 - 业务逻辑错误**
@settings(max_examples=100, deadline=None)
@given(
    business_error=st.sampled_from([
        # 抽签相关业务错误（需要先登录）
        ('already_drawn', 'ALREADY_CHECKED_IN'),
        ('insufficient_coins', 'INSUFFICIENT_COINS'),
        
        # MBTI相关业务错误
        ('invalid_answers', 'INVALID_MBTI_ANSWERS'),
        ('incomplete_answers', 'INVALID_MBTI_ANSWERS'),
    ])
)
def test_business_error_response_format(app, business_error):
    """
    Property 11: API错误响应标准化 - 业务逻辑错误
    **Validates: Requirements 5.9**
    
    For any business logic error, the response should follow the standard format
    with appropriate error codes.
    """
    from app.utils.response import make_error_response
    
    error_type, expected_code = business_error
    
    with app.app_context():
        # 模拟不同的业务错误
        if error_type == 'already_drawn':
            response_tuple = make_error_response(
                "今日已签到",
                error_code="ALREADY_CHECKED_IN",
                status_code=400
            )
        elif error_type == 'insufficient_coins':
            response_tuple = make_error_response(
                "墨币不足",
                error_code="INSUFFICIENT_COINS",
                status_code=400
            )
        elif error_type == 'invalid_answers':
            response_tuple = make_error_response(
                "MBTI答案无效",
                error_code="INVALID_MBTI_ANSWERS",
                status_code=400
            )
        elif error_type == 'incomplete_answers':
            response_tuple = make_error_response(
                "MBTI答案不完整",
                error_code="INVALID_MBTI_ANSWERS",
                status_code=400
            )
        
        response_json = response_tuple[0].get_json()
        status_code = response_tuple[1]
        
        # 验证标准错误格式
        assert response_json['ok'] is False, "Business error should have 'ok': False"
        assert 'error' in response_json, "Business error must contain 'error' field"
        assert isinstance(response_json['error'], str), "Error message should be a string"
        
        assert 'error_code' in response_json, "Business error must contain 'error_code' field"
        assert response_json['error_code'] == expected_code, \
            f"Expected error code {expected_code}, got {response_json['error_code']}"
        
        assert status_code == 400, "Business errors should return 400 status code"


# **Property 11: API错误响应标准化 - HTTP状态码语义**
@settings(max_examples=100, deadline=None)
@given(
    status_scenario=st.sampled_from([
        # 4xx 客户端错误
        (400, 'BAD_REQUEST', '请求参数错误'),
        (401, 'UNAUTHORIZED', '未授权'),
        (403, 'FORBIDDEN', '禁止访问'),
        (404, 'NOT_FOUND', '资源不存在'),
        
        # 5xx 服务器错误
        (500, 'INTERNAL_ERROR', '服务器内部错误'),
        (503, 'SERVICE_UNAVAILABLE', '服务暂时不可用'),
    ])
)
def test_http_status_code_semantics(app, status_scenario):
    """
    Property 11: API错误响应标准化 - HTTP状态码语义
    **Validates: Requirements 5.9, 5.11**
    
    For any error response, the HTTP status code should correctly reflect
    the type of error:
    - 4xx: Client errors
    - 5xx: Server errors
    """
    from app.utils.response import make_error_response
    
    status_code, error_code, error_message = status_scenario
    
    with app.app_context():
        response_tuple = make_error_response(
            error_message,
            error_code=error_code,
            status_code=status_code
        )
        
        response_json = response_tuple[0].get_json()
        actual_status = response_tuple[1]
        
        # 验证状态码匹配
        assert actual_status == status_code, \
            f"Expected status code {status_code}, got {actual_status}"
        
        # 验证状态码范围
        if 400 <= status_code < 500:
            # 客户端错误
            assert 400 <= actual_status < 500, \
                "Client errors should have 4xx status codes"
        elif 500 <= status_code < 600:
            # 服务器错误
            assert 500 <= actual_status < 600, \
                "Server errors should have 5xx status codes"
        
        # 验证错误响应格式
        assert response_json['ok'] is False
        assert response_json['error'] == error_message
        assert response_json['error_code'] == error_code


# **Property 11: API错误响应标准化 - 错误消息一致性**
@settings(max_examples=100, deadline=None)
@given(
    error_message=st.text(min_size=1, max_size=200, alphabet=st.characters(
        whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs'),
        whitelist_characters='，。！？、'
    )),
    error_code=st.text(
        min_size=1,
        max_size=50,
        alphabet=st.characters(whitelist_categories=('Lu', 'Nd'), whitelist_characters='_')
    )
)
def test_error_message_consistency(app, error_message, error_code):
    """
    Property 11: API错误响应标准化 - 错误消息一致性
    **Validates: Requirements 5.9**
    
    For any error message and code, the response should preserve them exactly
    without modification.
    """
    from app.utils.response import make_error_response
    
    with app.app_context():
        response_tuple = make_error_response(
            error_message,
            error_code=error_code,
            status_code=400
        )
        
        response_json = response_tuple[0].get_json()
        
        # 验证错误消息和代码完全一致
        assert response_json['error'] == error_message, \
            "Error message should be preserved exactly"
        assert response_json['error_code'] == error_code, \
            "Error code should be preserved exactly"
        
        # 验证基本格式
        assert response_json['ok'] is False
        assert isinstance(response_json['error'], str)
        assert isinstance(response_json['error_code'], str)


# **Property 11: API错误响应标准化 - 可选数据字段**
@settings(max_examples=100, deadline=None)
@given(
    additional_data=st.one_of(
        st.none(),
        st.dictionaries(
            st.text(min_size=1, max_size=20),
            st.one_of(st.text(max_size=50), st.integers(), st.booleans()),
            max_size=5
        )
    )
)
def test_error_response_with_additional_data(app, additional_data):
    """
    Property 11: API错误响应标准化 - 可选数据字段
    **Validates: Requirements 5.9**
    
    Error responses can optionally include additional details while maintaining
    the standard format.
    """
    from app.utils.response import make_error_response
    
    with app.app_context():
        response_tuple = make_error_response(
            "测试错误",
            error_code="TEST_ERROR",
            status_code=400,
            details=additional_data
        )
        
        response_json = response_tuple[0].get_json()
        
        # 验证标准字段存在
        assert response_json['ok'] is False
        assert 'error' in response_json
        assert 'error_code' in response_json
        
        # 验证可选详情字段
        if additional_data is not None:
            assert 'details' in response_json, \
                "Response should contain 'details' field when additional data is provided"
            assert response_json['details'] == additional_data, \
                "Additional details should be preserved exactly"
        else:
            # 如果没有额外数据，details字段可能不存在或为None
            if 'details' in response_json:
                assert response_json['details'] is None
