"""
认证端点属性测试
使用 hypothesis 进行属性测试，验证认证端点的访问控制
Property 12: 认证端点访问控制
Validates: Requirements 5.10
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app import create_app
from app.extensions import db as _db
from app.models.user import User
from werkzeug.security import generate_password_hash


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


@pytest.fixture(scope='function')
def test_user(app, db_session):
    """Create a test user"""
    import uuid
    with app.app_context():
        user = User(
            uid=str(uuid.uuid4()),
            email='test@example.com',
            username='testuser',
            password_hash=generate_password_hash('testpassword123'),
            is_verified=True,
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
        yield user
        db_session.delete(user)
        db_session.commit()


# **Property 12: 认证端点访问控制**
@settings(max_examples=100, deadline=None)
@given(
    protected_endpoint=st.sampled_from([
        # 对话相关端点
        '/api/conversation/list',
        
        # 玄学工具端点
        '/api/metaphysics/checkin-status',
        '/api/metaphysics/ink-coins',
        '/api/metaphysics/ink-coins/transactions',
        '/api/metaphysics/fortune-history',
        '/api/metaphysics/mbti/result',
        
        # 用户信息端点
        '/auth/me',
    ])
)
def test_protected_endpoints_require_authentication(client, protected_endpoint):
    """
    Property 12: 认证端点访问控制
    **Validates: Requirements 5.10**
    
    For any protected endpoint, requests without valid authentication
    should return 401 status code and be rejected.
    """
    # 尝试访问受保护的端点（不提供认证）
    response = client.get(protected_endpoint)
    
    # 验证返回401状态码
    assert response.status_code == 401, \
        f"Protected endpoint {protected_endpoint} should return 401 without auth, got {response.status_code}"
    
    # 验证响应是JSON格式
    assert 'application/json' in response.content_type, \
        f"Error response should be JSON, got {response.content_type}"
    
    # 验证错误响应格式
    data = response.get_json()
    assert data is not None, "Response should have JSON body"
    assert 'ok' in data, "Response should contain 'ok' field"
    assert data['ok'] is False, "Unauthorized response should have 'ok': False"
    assert 'error' in data, "Unauthorized response should contain 'error' field"


# **Property 12: 认证端点访问控制 - POST请求**
@settings(max_examples=100, deadline=None)
@given(
    protected_post_endpoint=st.sampled_from([
        # 抽签相关POST端点
        ('/api/metaphysics/omikuji-draw', {}),
        ('/api/metaphysics/omikuji-claim', {}),
        
        # MBTI相关POST端点
        ('/api/metaphysics/mbti/submit', {'answers': {}}),
        
        # 对话相关POST端点
        ('/api/conversation/continue', {'conversation_id': 1, 'message': 'test'}),
    ])
)
def test_protected_post_endpoints_require_authentication(client, protected_post_endpoint):
    """
    Property 12: 认证端点访问控制 - POST请求
    **Validates: Requirements 5.10**
    
    For any protected POST endpoint, requests without valid authentication
    should return 401 status code and be rejected.
    """
    endpoint, data = protected_post_endpoint
    
    # 尝试访问受保护的POST端点（不提供认证）
    response = client.post(endpoint, json=data)
    
    # 验证返回401状态码
    assert response.status_code == 401, \
        f"Protected POST endpoint {endpoint} should return 401 without auth, got {response.status_code}"
    
    # 验证响应是JSON格式
    assert 'application/json' in response.content_type, \
        f"Error response should be JSON, got {response.content_type}"
    
    # 验证错误响应格式
    response_data = response.get_json()
    assert response_data is not None, "Response should have JSON body"
    assert 'ok' in response_data, "Response should contain 'ok' field"
    assert response_data['ok'] is False, "Unauthorized response should have 'ok': False"
    assert 'error' in response_data, "Unauthorized response should contain 'error' field"


# **Property 12: 认证端点访问控制 - 无效Token**
@settings(max_examples=100, deadline=None)
@given(
    invalid_token=st.one_of(
        st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        st.just('invalid_token_12345'),
        st.just(''),
        st.just('Bearer '),
    ),
    protected_endpoint=st.sampled_from([
        '/api/metaphysics/checkin-status',
        '/api/metaphysics/ink-coins',
        '/auth/me',
    ])
)
def test_invalid_token_rejected(client, invalid_token, protected_endpoint):
    """
    Property 12: 认证端点访问控制 - 无效Token
    **Validates: Requirements 5.10**
    
    For any protected endpoint, requests with invalid authentication tokens
    should return 401 status code and be rejected.
    """
    # 使用无效token访问受保护的端点
    headers = {'Authorization': f'Bearer {invalid_token}'}
    response = client.get(protected_endpoint, headers=headers)
    
    # 验证返回401状态码
    assert response.status_code == 401, \
        f"Invalid token should return 401, got {response.status_code}"
    
    # 验证响应格式
    data = response.get_json()
    if data is not None:  # 某些情况下可能返回HTML
        assert 'ok' in data or 'error' in data, \
            "Response should contain error information"


# **Property 12: 认证端点访问控制 - 公开端点不需要认证**
@settings(max_examples=100, deadline=None)
@given(
    public_endpoint=st.sampled_from([
        # 认证相关公开端点
        '/auth/captcha',
        '/auth/verify',
        
        # 健康检查端点
        '/health',
        '/status',
    ])
)
def test_public_endpoints_accessible_without_auth(client, public_endpoint):
    """
    Property 12: 认证端点访问控制 - 公开端点
    **Validates: Requirements 5.10**
    
    For any public endpoint, requests without authentication should succeed
    (not return 401).
    """
    # 访问公开端点（不提供认证）
    response = client.get(public_endpoint)
    
    # 验证不返回401状态码
    assert response.status_code != 401, \
        f"Public endpoint {public_endpoint} should not require authentication, got {response.status_code}"
    
    # 公开端点应该返回2xx或4xx（但不是401）
    assert response.status_code < 500, \
        f"Public endpoint should not return server error, got {response.status_code}"


# **Property 12: 认证端点访问控制 - 会话认证**
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    protected_endpoint=st.sampled_from([
        '/api/metaphysics/checkin-status',
        '/api/metaphysics/ink-coins',
        '/auth/me',
    ])
)
def test_session_authentication_required(client, test_user, protected_endpoint):
    """
    Property 12: 认证端点访问控制 - 会话认证
    **Validates: Requirements 5.10**
    
    For any protected endpoint, valid session authentication should allow access.
    """
    # 先登录获取会话
    login_response = client.post('/auth/login', json={
        'email': 'test@example.com',
        'password': 'testpassword123'
    })
    
    # 验证登录成功
    assert login_response.status_code == 200, "Login should succeed"
    
    # 使用会话访问受保护的端点
    response = client.get(protected_endpoint)
    
    # 验证不返回401（可能返回其他错误，但不应该是认证错误）
    # 注意：某些端点可能因为其他原因返回错误，但不应该是401
    if response.status_code == 401:
        data = response.get_json()
        # 如果返回401，应该不是因为缺少认证
        pytest.fail(f"Authenticated request to {protected_endpoint} returned 401: {data}")


# **Property 12: 认证端点访问控制 - 认证信息一致性**
@settings(max_examples=100, deadline=None)
@given(
    endpoint_pair=st.sampled_from([
        # 同一资源的不同操作应该有相同的认证要求
        ('/api/metaphysics/ink-coins', '/api/metaphysics/ink-coins/transactions'),
        ('/api/metaphysics/checkin-status', '/api/metaphysics/fortune-history'),
    ])
)
def test_related_endpoints_consistent_auth(client, endpoint_pair):
    """
    Property 12: 认证端点访问控制 - 认证信息一致性
    **Validates: Requirements 5.10**
    
    For any pair of related endpoints, they should have consistent
    authentication requirements.
    """
    endpoint1, endpoint2 = endpoint_pair
    
    # 访问两个端点（不提供认证）
    response1 = client.get(endpoint1)
    response2 = client.get(endpoint2)
    
    # 验证两个端点的认证要求一致
    # 如果一个需要认证（返回401），另一个也应该需要
    if response1.status_code == 401:
        assert response2.status_code == 401, \
            f"Related endpoints should have consistent auth: {endpoint1} requires auth but {endpoint2} doesn't"
    
    if response2.status_code == 401:
        assert response1.status_code == 401, \
            f"Related endpoints should have consistent auth: {endpoint2} requires auth but {endpoint1} doesn't"


# **Property 12: 认证端点访问控制 - 错误消息不泄露信息**
@settings(max_examples=100, deadline=None)
@given(
    protected_endpoint=st.sampled_from([
        '/api/metaphysics/checkin-status',
        '/api/metaphysics/ink-coins',
        '/auth/me',
    ])
)
def test_auth_error_no_information_leakage(client, protected_endpoint):
    """
    Property 12: 认证端点访问控制 - 错误消息安全性
    **Validates: Requirements 5.10**
    
    For any protected endpoint, authentication error messages should not
    leak sensitive information about the system or users.
    """
    # 尝试访问受保护的端点（不提供认证）
    response = client.get(protected_endpoint)
    
    if response.status_code == 401:
        data = response.get_json()
        if data and 'error' in data:
            error_message = data['error'].lower()
            
            # 验证错误消息不包含敏感信息
            sensitive_keywords = [
                'database', 'sql', 'query', 'table', 'column',
                'password', 'hash', 'secret', 'key',
                'user_id', 'email', 'username',
                'stack', 'trace', 'exception'
            ]
            
            for keyword in sensitive_keywords:
                assert keyword not in error_message, \
                    f"Auth error message should not contain sensitive keyword '{keyword}': {error_message}"
