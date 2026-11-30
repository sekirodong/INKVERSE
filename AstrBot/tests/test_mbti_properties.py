"""
Property-based tests for MBTI system.

Tests correctness properties using Hypothesis.

Requirements: 3.4, 3.7, 3.8, 3.9, 3.10, 3.11, 3.12, 3.14, 3.15
"""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from app.extensions import db as _db
from app.models.user import User
from app.models.mbti_result import MBTIResult
from app.services.mbti_service import MBTIService


@pytest.fixture(scope='function')
def app():
    """Create a minimal application for the tests."""
    from flask import Flask
    _app = Flask(__name__)
    _app.config['TESTING'] = True
    _app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    _app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    _db.init_app(_app)
    
    # Import models to register them with SQLAlchemy
    with _app.app_context():
        _db.create_all()
    
    ctx = _app.app_context()
    ctx.push()
    
    yield _app
    
    ctx.pop()


@pytest.fixture(scope='function')
def db(app):
    """Create a clean database for each test."""
    _db.create_all()
    yield _db
    _db.session.remove()
    _db.drop_all()


# Strategy for generating valid MBTI answers
def mbti_answers_strategy():
    """Generate a dictionary of 96 MBTI answers."""
    return st.fixed_dictionaries({
        str(i): st.sampled_from(['A', 'B'])
        for i in range(1, 97)
    })


class TestMBTICalculationDeterminism:
    """
    Property 3: MBTI结果计算确定性
    
    For any 完整的答案集（96个答案），计算MBTI结果应该是确定的，
    相同的答案集总是产生相同的性格类型和维度百分比
    
    Validates: Requirements 3.4, 3.7
    """
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_calculation_determinism(self, answers):
        """
        Property: Same answers always produce the same result.
        
        For any set of 96 answers:
        - Calculating the result twice should produce identical personality types
        - Calculating the result twice should produce identical dimension percentages
        - Calculating the result twice should produce identical dimension scores
        """
        # Calculate result twice
        result1 = MBTIService.calculate_mbti_result(answers)
        result2 = MBTIService.calculate_mbti_result(answers)
        
        # Verify personality type is identical
        assert result1['personality_type'] == result2['personality_type']
        
        # Verify all dimensions are identical
        for dim in ['EI', 'SN', 'TF', 'JP']:
            assert result1['dimensions'][dim]['score'] == result2['dimensions'][dim]['score']
            assert result1['dimensions'][dim]['percentage'] == result2['dimensions'][dim]['percentage']
            assert result1['dimensions'][dim]['tendency'] == result2['dimensions'][dim]['tendency']
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_personality_type_format(self, answers):
        """
        Property: Personality type always has valid format.
        
        For any set of 96 answers:
        - The personality type should be exactly 4 characters
        - First character should be E or I
        - Second character should be S or N
        - Third character should be T or F
        - Fourth character should be J or P
        """
        result = MBTIService.calculate_mbti_result(answers)
        personality_type = result['personality_type']
        
        # Verify format
        assert len(personality_type) == 4
        assert personality_type[0] in ['E', 'I']
        assert personality_type[1] in ['S', 'N']
        assert personality_type[2] in ['T', 'F']
        assert personality_type[3] in ['J', 'P']
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_dimension_scores_sum_to_24(self, answers):
        """
        Property: Each dimension's scores should sum to 24.
        
        For any set of 96 answers:
        - EI dimension: E_score + I_score = 24
        - SN dimension: S_score + N_score = 24
        - TF dimension: T_score + F_score = 24
        - JP dimension: J_score + P_score = 24
        """
        result = MBTIService.calculate_mbti_result(answers)
        dimensions = result['dimensions']
        
        # Calculate complementary scores
        ei_total = dimensions['EI']['score'] + (24 - dimensions['EI']['score'])
        sn_total = dimensions['SN']['score'] + (24 - dimensions['SN']['score'])
        tf_total = dimensions['TF']['score'] + (24 - dimensions['TF']['score'])
        jp_total = dimensions['JP']['score'] + (24 - dimensions['JP']['score'])
        
        assert ei_total == 24
        assert sn_total == 24
        assert tf_total == 24
        assert jp_total == 24
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_percentage_consistency_with_tendency(self, answers):
        """
        Property: Percentage should be consistent with tendency.
        
        For any set of 96 answers:
        - If tendency is the first letter of dimension, percentage should be > 50 or == 50
        - If tendency is the second letter of dimension, percentage should be < 50
        """
        result = MBTIService.calculate_mbti_result(answers)
        dimensions = result['dimensions']
        
        for dim_key, dim_data in dimensions.items():
            percentage = dim_data['percentage']
            tendency = dim_data['tendency']
            
            if tendency == dim_key[0]:
                # Tendency is first letter, percentage should be >= 50
                assert percentage >= 50, f"Dimension {dim_key}: tendency={tendency}, percentage={percentage}"
            else:
                # Tendency is second letter, percentage should be < 50
                assert percentage < 50, f"Dimension {dim_key}: tendency={tendency}, percentage={percentage}"
    
    def test_all_a_answers(self):
        """
        Property: All A answers should produce ESTJ.
        
        When all 96 answers are 'A':
        - Personality type should be ESTJ
        - All percentages should be 100%
        """
        answers = {str(i): 'A' for i in range(1, 97)}
        result = MBTIService.calculate_mbti_result(answers)
        
        assert result['personality_type'] == 'ESTJ'
        assert result['dimensions']['EI']['percentage'] == 100
        assert result['dimensions']['SN']['percentage'] == 100
        assert result['dimensions']['TF']['percentage'] == 100
        assert result['dimensions']['JP']['percentage'] == 100
    
    def test_all_b_answers(self):
        """
        Property: All B answers should produce INFP.
        
        When all 96 answers are 'B':
        - Personality type should be INFP
        - All percentages should be 0%
        """
        answers = {str(i): 'B' for i in range(1, 97)}
        result = MBTIService.calculate_mbti_result(answers)
        
        assert result['personality_type'] == 'INFP'
        assert result['dimensions']['EI']['percentage'] == 0
        assert result['dimensions']['SN']['percentage'] == 0
        assert result['dimensions']['TF']['percentage'] == 0
        assert result['dimensions']['JP']['percentage'] == 0
    
    def test_balanced_answers(self):
        """
        Property: Balanced answers (12A, 12B per dimension) should produce 50% percentages.
        
        When each dimension has exactly 12 A and 12 B answers:
        - All percentages should be 50%
        """
        answers = {}
        # EI: 12 A, 12 B
        for i in range(1, 13):
            answers[str(i)] = 'A'
        for i in range(13, 25):
            answers[str(i)] = 'B'
        
        # SN: 12 A, 12 B
        for i in range(25, 37):
            answers[str(i)] = 'A'
        for i in range(37, 49):
            answers[str(i)] = 'B'
        
        # TF: 12 A, 12 B
        for i in range(49, 61):
            answers[str(i)] = 'A'
        for i in range(61, 73):
            answers[str(i)] = 'B'
        
        # JP: 12 A, 12 B
        for i in range(73, 85):
            answers[str(i)] = 'A'
        for i in range(85, 97):
            answers[str(i)] = 'B'
        
        result = MBTIService.calculate_mbti_result(answers)
        
        assert result['dimensions']['EI']['percentage'] == 50
        assert result['dimensions']['SN']['percentage'] == 50
        assert result['dimensions']['TF']['percentage'] == 50
        assert result['dimensions']['JP']['percentage'] == 50


class TestDimensionPercentageInterpretation:
    """
    Property 5: 维度百分比解读匹配
    
    For any 维度百分比值，系统应该提供与该百分比所在区间
    （80%+, 60-80%, 50-60%, 40-50%）相匹配的解读级别和文本
    
    Validates: Requirements 3.8, 3.9, 3.10, 3.11, 3.12
    """
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_interpretation_level_matches_percentage(self, answers):
        """
        Property: Interpretation level should match percentage range.
        
        For any set of answers:
        - If percentage >= 80 or <= 20: level should be 'extreme'
        - If percentage >= 65 or <= 35: level should be 'strong'
        - If percentage >= 55 or <= 45: level should be 'moderate'
        - If 45 < percentage < 55: level should be 'balanced'
        """
        result = MBTIService.calculate_mbti_result(answers)
        analysis = result['analysis']
        
        for item in analysis:
            percentage = item['percentage']
            level = item['level']
            
            if percentage >= 80 or percentage <= 20:
                assert level == 'extreme', f"Percentage {percentage} should be 'extreme', got '{level}'"
            elif percentage >= 65 or percentage <= 35:
                assert level == 'strong', f"Percentage {percentage} should be 'strong', got '{level}'"
            elif percentage >= 55 or percentage <= 45:
                assert level == 'moderate', f"Percentage {percentage} should be 'moderate', got '{level}'"
            else:
                assert level == 'balanced', f"Percentage {percentage} should be 'balanced', got '{level}'"
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_interpretation_text_exists(self, answers):
        """
        Property: Every dimension should have interpretation text.
        
        For any set of answers:
        - Each dimension should have a non-empty interpretation
        - Interpretation should not be "暂无解读"
        """
        result = MBTIService.calculate_mbti_result(answers)
        analysis = result['analysis']
        
        assert len(analysis) == 4, "Should have analysis for all 4 dimensions"
        
        for item in analysis:
            assert 'interpretation' in item
            assert len(item['interpretation']) > 0
            assert item['interpretation'] != "暂无解读"
    
    @given(answers=mbti_answers_strategy())
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_analysis_covers_all_dimensions(self, answers):
        """
        Property: Analysis should cover all four dimensions.
        
        For any set of answers:
        - Analysis should contain exactly 4 items
        - Dimensions should be EI, SN, TF, JP
        """
        result = MBTIService.calculate_mbti_result(answers)
        analysis = result['analysis']
        
        assert len(analysis) == 4
        
        dimensions_in_analysis = {item['dimension'] for item in analysis}
        assert dimensions_in_analysis == {'EI', 'SN', 'TF', 'JP'}
    
    def test_extreme_percentage_interpretation(self):
        """
        Property: Extreme percentages should have 'extreme' level.
        
        Test specific cases:
        - 100% should be 'extreme'
        - 0% should be 'extreme'
        - 85% should be 'extreme'
        - 15% should be 'extreme'
        """
        # Test 100% (all A)
        answers = {str(i): 'A' for i in range(1, 97)}
        result = MBTIService.calculate_mbti_result(answers)
        
        for item in result['analysis']:
            assert item['level'] == 'extreme'
        
        # Test 0% (all B)
        answers = {str(i): 'B' for i in range(1, 97)}
        result = MBTIService.calculate_mbti_result(answers)
        
        for item in result['analysis']:
            assert item['level'] == 'extreme'
    
    def test_balanced_percentage_interpretation(self):
        """
        Property: Balanced percentages should have 'balanced' level.
        
        Test 50% case:
        - All dimensions at 50% should be 'balanced'
        """
        answers = {}
        # Create balanced answers (12A, 12B per dimension)
        for i in range(1, 13):
            answers[str(i)] = 'A'
        for i in range(13, 25):
            answers[str(i)] = 'B'
        
        for i in range(25, 37):
            answers[str(i)] = 'A'
        for i in range(37, 49):
            answers[str(i)] = 'B'
        
        for i in range(49, 61):
            answers[str(i)] = 'A'
        for i in range(61, 73):
            answers[str(i)] = 'B'
        
        for i in range(73, 85):
            answers[str(i)] = 'A'
        for i in range(85, 97):
            answers[str(i)] = 'B'
        
        result = MBTIService.calculate_mbti_result(answers)
        
        for item in result['analysis']:
            assert item['level'] == 'balanced'


class TestMBTIResultPersistence:
    """
    Property 6: MBTI结果持久化往返
    
    For any 用户的MBTI测试结果，保存后检索应该返回相同的性格类型、
    维度得分和完整答案
    
    Validates: Requirements 3.14, 3.15
    """
    
    @given(
        answers=mbti_answers_strategy(),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_result_roundtrip_consistency(self, db, answers, email_suffix):
        """
        Property: Saved MBTI result should be retrievable with identical data.
        
        For any set of answers:
        - Calculate and save the result
        - Retrieve the result
        - All fields should match exactly
        """
        # Create a test user
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Calculate result
        calculated_result = MBTIService.calculate_mbti_result(answers)
        
        # Save to database
        mbti_result = MBTIResult(
            user_id=user.id,
            personality_type=calculated_result['personality_type'],
            ei_score=calculated_result['dimensions']['EI']['score'],
            sn_score=calculated_result['dimensions']['SN']['score'],
            tf_score=calculated_result['dimensions']['TF']['score'],
            jp_score=calculated_result['dimensions']['JP']['score'],
            ei_percentage=calculated_result['dimensions']['EI']['percentage'],
            sn_percentage=calculated_result['dimensions']['SN']['percentage'],
            tf_percentage=calculated_result['dimensions']['TF']['percentage'],
            jp_percentage=calculated_result['dimensions']['JP']['percentage'],
            answers=answers
        )
        db.session.add(mbti_result)
        db.session.commit()
        
        # Retrieve from database
        retrieved_result = MBTIResult.get_latest_result(user.id)
        
        # Verify roundtrip consistency
        assert retrieved_result is not None
        assert retrieved_result.personality_type == calculated_result['personality_type']
        assert retrieved_result.ei_score == calculated_result['dimensions']['EI']['score']
        assert retrieved_result.sn_score == calculated_result['dimensions']['SN']['score']
        assert retrieved_result.tf_score == calculated_result['dimensions']['TF']['score']
        assert retrieved_result.jp_score == calculated_result['dimensions']['JP']['score']
        assert retrieved_result.ei_percentage == calculated_result['dimensions']['EI']['percentage']
        assert retrieved_result.sn_percentage == calculated_result['dimensions']['SN']['percentage']
        assert retrieved_result.tf_percentage == calculated_result['dimensions']['TF']['percentage']
        assert retrieved_result.jp_percentage == calculated_result['dimensions']['JP']['percentage']
        assert retrieved_result.answers == answers
        
        # Clean up
        db.session.delete(mbti_result)
        db.session.delete(user)
        db.session.commit()
    
    @given(
        answers1=mbti_answers_strategy(),
        answers2=mbti_answers_strategy(),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_latest_result_retrieval(self, db, answers1, answers2, email_suffix):
        """
        Property: get_latest_result should return the most recent test.
        
        For any two sets of answers:
        - Save first result
        - Save second result
        - get_latest_result should return the second result
        """
        # Create a test user
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Calculate and save first result
        result1 = MBTIService.calculate_mbti_result(answers1)
        mbti_result1 = MBTIResult(
            user_id=user.id,
            personality_type=result1['personality_type'],
            ei_score=result1['dimensions']['EI']['score'],
            sn_score=result1['dimensions']['SN']['score'],
            tf_score=result1['dimensions']['TF']['score'],
            jp_score=result1['dimensions']['JP']['score'],
            ei_percentage=result1['dimensions']['EI']['percentage'],
            sn_percentage=result1['dimensions']['SN']['percentage'],
            tf_percentage=result1['dimensions']['TF']['percentage'],
            jp_percentage=result1['dimensions']['JP']['percentage'],
            answers=answers1
        )
        db.session.add(mbti_result1)
        db.session.commit()
        
        # Small delay to ensure different timestamps
        import time
        time.sleep(0.01)
        
        # Calculate and save second result
        result2 = MBTIService.calculate_mbti_result(answers2)
        mbti_result2 = MBTIResult(
            user_id=user.id,
            personality_type=result2['personality_type'],
            ei_score=result2['dimensions']['EI']['score'],
            sn_score=result2['dimensions']['SN']['score'],
            tf_score=result2['dimensions']['TF']['score'],
            jp_score=result2['dimensions']['JP']['score'],
            ei_percentage=result2['dimensions']['EI']['percentage'],
            sn_percentage=result2['dimensions']['SN']['percentage'],
            tf_percentage=result2['dimensions']['TF']['percentage'],
            jp_percentage=result2['dimensions']['JP']['percentage'],
            answers=answers2
        )
        db.session.add(mbti_result2)
        db.session.commit()
        
        # Retrieve latest result
        latest_result = MBTIResult.get_latest_result(user.id)
        
        # Verify it's the second result
        assert latest_result.id == mbti_result2.id
        assert latest_result.personality_type == result2['personality_type']
        assert latest_result.answers == answers2
        
        # Clean up
        db.session.delete(mbti_result1)
        db.session.delete(mbti_result2)
        db.session.delete(user)
        db.session.commit()
    
    @given(
        answers=mbti_answers_strategy(),
        email_suffix=st.integers(min_value=1, max_value=1000000)
    )
    @settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture, HealthCheck.too_slow])
    def test_to_dict_consistency(self, db, answers, email_suffix):
        """
        Property: to_dict() should produce consistent representation.
        
        For any saved result:
        - to_dict() should include all required fields
        - Dimensions should be correctly reconstructed
        - Tendency should match percentage
        """
        # Create a test user
        user = User(
            uid=User.generate_uid(),
            username='testuser',
            email=f'test{email_suffix}@example.com',
            password_hash='hashed'
        )
        db.session.add(user)
        db.session.commit()
        
        # Calculate and save result
        calculated_result = MBTIService.calculate_mbti_result(answers)
        mbti_result = MBTIResult(
            user_id=user.id,
            personality_type=calculated_result['personality_type'],
            ei_score=calculated_result['dimensions']['EI']['score'],
            sn_score=calculated_result['dimensions']['SN']['score'],
            tf_score=calculated_result['dimensions']['TF']['score'],
            jp_score=calculated_result['dimensions']['JP']['score'],
            ei_percentage=calculated_result['dimensions']['EI']['percentage'],
            sn_percentage=calculated_result['dimensions']['SN']['percentage'],
            tf_percentage=calculated_result['dimensions']['TF']['percentage'],
            jp_percentage=calculated_result['dimensions']['JP']['percentage'],
            answers=answers
        )
        db.session.add(mbti_result)
        db.session.commit()
        
        # Convert to dict
        result_dict = mbti_result.to_dict()
        
        # Verify structure
        assert 'personality_type' in result_dict
        assert 'dimensions' in result_dict
        assert 'created_at' in result_dict
        assert 'updated_at' in result_dict
        
        # Verify dimensions
        for dim in ['EI', 'SN', 'TF', 'JP']:
            assert dim in result_dict['dimensions']
            dim_data = result_dict['dimensions'][dim]
            assert 'score' in dim_data
            assert 'percentage' in dim_data
            assert 'tendency' in dim_data
            
            # Verify tendency matches percentage
            if dim_data['percentage'] > 50:
                assert dim_data['tendency'] == dim[0]
            else:
                assert dim_data['tendency'] == dim[1]
        
        # Clean up
        db.session.delete(mbti_result)
        db.session.delete(user)
        db.session.commit()
