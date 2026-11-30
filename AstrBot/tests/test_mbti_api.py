"""
MBTI API单元测试
测试MBTI题目加载、答案提交、结果查询
Requirements: 5.9
"""
import pytest
from unittest.mock import patch
from flask import Flask
from app.extensions import db as _db
from app.models.user import User
from app.models.mbti_result import MBTIResult


@pytest.fixture(scope='module')
def test_app():
    """Create and configure a test Flask application with routes."""
    _app = Flask(__name__)
    _app.config['TESTING'] = True
    _app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    _app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    _app.config['SECRET_KEY'] = 'test-secret-key'
    
    # Initialize extensions
    _db.init_app(_app)
    
    # Register blueprints
    from app.routes.metaphysics import metaphysics_bp
    from app.routes.auth import auth_bp
    
    _app.register_blueprint(metaphysics_bp)
    _app.register_blueprint(auth_bp)
    
    # Create data directory and copy MBTI questions file
    import os
    import shutil
    with _app.app_context():
        data_dir = os.path.join(_app.root_path, 'data')
        os.makedirs(data_dir, exist_ok=True)
        
        # Copy MBTI questions file - use absolute path from project root
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        source_file = os.path.join(project_root, 'app', 'data', 'mbti_questions.json')
        dest_file = os.path.join(data_dir, 'mbti_questions.json')
        
        if os.path.exists(source_file):
            shutil.copy(source_file, dest_file)
        
        _db.create_all()
    
    yield _app


@pytest.fixture(scope='function')
def app(test_app):
    """Provide app context for each test."""
    ctx = test_app.app_context()
    ctx.push()
    yield test_app
    ctx.pop()


@pytest.fixture(scope='function')
def db(app):
    """Create a clean database for each test."""
    _db.session.remove()
    _db.drop_all()
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


@pytest.fixture
def client(test_app):
    """Create a test client for the Flask application."""
    return test_app.test_client()


@pytest.fixture
def test_user(db):
    """Create a test user."""
    user = User(
        uid=User.generate_uid(),
        username='testuser',
        email='test@example.com',
        password_hash='hashed_password'
    )
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def authenticated_client(client, test_user, app):
    """Create an authenticated client by mocking authentication."""
    # We'll patch AuthService.verify_token to return our test user
    with patch('app.services.auth_service.AuthService.verify_token', return_value=test_user):
        # Set a dummy cookie (Flask test client uses set_cookie differently)
        client.set_cookie(key='session_token', value='test_token', domain='localhost')
        yield client


class TestMBTIQuestionsAPI:
    """测试MBTI题目查询API"""
    
    def test_get_questions_success(self, client):
        """测试成功获取题目"""
        response = client.get('/api/metaphysics/mbti/questions')
        
        # Debug: print response if it fails
        if response.status_code != 200:
            print(f"Response status: {response.status_code}")
            print(f"Response data: {response.get_json()}")
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert 'questions' in data['data']
        assert 'dimensions' in data['data']
        
        # 验证题目数量
        questions = data['data']['questions']
        assert len(questions) == 96
        
        # 验证题目格式
        first_question = questions[0]
        assert 'id' in first_question
        assert 'dimension' in first_question
        assert 'question' in first_question
        assert 'option_a' in first_question
        assert 'option_b' in first_question
        
        # 验证维度信息
        dimensions = data['data']['dimensions']
        assert 'EI' in dimensions
        assert 'SN' in dimensions
        assert 'TF' in dimensions
        assert 'JP' in dimensions
    
    def test_questions_ordered_by_id(self, client):
        """测试题目按ID排序"""
        response = client.get('/api/metaphysics/mbti/questions')
        data = response.get_json()
        
        questions = data['data']['questions']
        for i in range(len(questions) - 1):
            assert questions[i]['id'] < questions[i + 1]['id']
    
    def test_questions_dimension_distribution(self, client):
        """测试题目维度分布"""
        response = client.get('/api/metaphysics/mbti/questions')
        data = response.get_json()
        
        questions = data['data']['questions']
        
        # 统计每个维度的题目数量
        dimension_counts = {}
        for q in questions:
            dim = q['dimension']
            dimension_counts[dim] = dimension_counts.get(dim, 0) + 1
        
        # 每个维度应该有24道题
        assert dimension_counts['EI'] == 24
        assert dimension_counts['SN'] == 24
        assert dimension_counts['TF'] == 24
        assert dimension_counts['JP'] == 24


class TestMBTISubmitAPI:
    """测试MBTI提交API"""
    
    def test_submit_success(self, authenticated_client):
        """测试成功提交答案"""
        # 构建完整的答案
        answers = {str(i): 'A' if i % 2 == 0 else 'B' for i in range(1, 97)}
        
        response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert 'personality_type' in data['data']
        assert 'dimensions' in data['data']
        assert 'description' in data['data']
        assert 'analysis' in data['data']
        
        # 验证性格类型格式
        personality_type = data['data']['personality_type']
        assert len(personality_type) == 4
        assert personality_type[0] in ['E', 'I']
        assert personality_type[1] in ['S', 'N']
        assert personality_type[2] in ['T', 'F']
        assert personality_type[3] in ['J', 'P']
    
    def test_submit_without_auth(self, client):
        """测试未认证提交"""
        answers = {str(i): 'A' for i in range(1, 97)}
        
        response = client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        assert response.status_code == 401
    
    def test_submit_incomplete_answers(self, authenticated_client):
        """测试提交不完整的答案"""
        # 只提交50道题的答案
        answers = {str(i): 'A' for i in range(1, 51)}
        
        response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['ok'] is False
        assert 'INVALID_MBTI_ANSWERS' in data['error_code']
    
    def test_submit_invalid_answer_value(self, authenticated_client):
        """测试提交无效的答案值"""
        answers = {str(i): 'A' if i != 50 else 'C' for i in range(1, 97)}
        
        response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['ok'] is False
        assert 'INVALID_MBTI_ANSWERS' in data['error_code']
    
    def test_submit_invalid_question_id(self, authenticated_client):
        """测试提交无效的题目ID"""
        answers = {str(i): 'A' for i in range(1, 96)}
        answers['999'] = 'A'  # 无效的题目ID
        
        response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['ok'] is False
    
    def test_submit_missing_answers(self, authenticated_client):
        """测试缺少答案数据"""
        response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={}
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['ok'] is False
        assert 'MISSING_PARAMETER' in data['error_code']


class TestMBTIResultAPI:
    """测试MBTI结果查询API"""
    
    def test_get_result_success(self, authenticated_client):
        """测试成功获取结果"""
        # 先提交一次测试
        answers = {str(i): 'A' if i % 2 == 0 else 'B' for i in range(1, 97)}
        authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        
        # 获取结果
        response = authenticated_client.get('/api/metaphysics/mbti/result')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['ok'] is True
        assert 'personality_type' in data['data']
        assert 'dimensions' in data['data']
        assert 'description' in data['data']
        assert 'analysis' in data['data']
        assert 'created_at' in data['data']
        assert 'updated_at' in data['data']
    
    def test_get_result_without_auth(self, client):
        """测试未认证获取结果"""
        response = client.get('/api/metaphysics/mbti/result')
        
        assert response.status_code == 401
    
    def test_get_result_no_test_taken(self, authenticated_client):
        """测试未进行测试时获取结果"""
        response = authenticated_client.get('/api/metaphysics/mbti/result')
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['ok'] is False
        assert 'NO_MBTI_RESULT' in data['error_code']
    
    def test_get_latest_result(self, authenticated_client):
        """测试获取最新结果"""
        # 提交第一次测试
        answers1 = {str(i): 'A' for i in range(1, 97)}
        authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers1}
        )
        
        # 提交第二次测试
        answers2 = {str(i): 'B' for i in range(1, 97)}
        response2 = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers2}
        )
        
        # 获取结果应该是最新的
        response = authenticated_client.get('/api/metaphysics/mbti/result')
        
        data = response.get_json()
        result2_data = response2.get_json()
        
        # 验证返回的是最新的结果
        assert data['data']['personality_type'] == result2_data['data']['personality_type']


class TestMBTIIntegration:
    """MBTI API集成测试"""
    
    def test_full_mbti_flow(self, authenticated_client):
        """测试完整的MBTI流程"""
        # 1. 获取题目
        questions_response = authenticated_client.get('/api/metaphysics/mbti/questions')
        assert questions_response.status_code == 200
        questions_data = questions_response.get_json()
        assert len(questions_data['data']['questions']) == 96
        
        # 2. 提交答案
        answers = {str(i): 'A' if i <= 48 else 'B' for i in range(1, 97)}
        submit_response = authenticated_client.post(
            '/api/metaphysics/mbti/submit',
            json={'answers': answers}
        )
        assert submit_response.status_code == 200
        submit_data = submit_response.get_json()
        personality_type = submit_data['data']['personality_type']
        
        # 3. 获取结果
        result_response = authenticated_client.get('/api/metaphysics/mbti/result')
        assert result_response.status_code == 200
        result_data = result_response.get_json()
        
        # 验证结果一致性
        assert result_data['data']['personality_type'] == personality_type
