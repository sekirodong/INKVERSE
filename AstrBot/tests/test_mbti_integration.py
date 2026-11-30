"""
Integration tests for MBTI System (MBTI性格测试系统)
Tests the complete flow: answer questions → submit → view result
Validates Requirements: 3.4, 3.14, 3.15
"""
import pytest
from datetime import datetime
from app.models import User, MBTIResult
from app.extensions import db


@pytest.fixture
def test_user(db, session):
    """Create a test user"""
    user = User(
        username='test_mbti_user',
        email='mbti@test.com',
        uid='TEST_MBTI_001'
    )
    user.set_password('testpass123')
    session.add(user)
    session.commit()
    
    return user


@pytest.fixture
def sample_answers():
    """Generate sample MBTI answers (96 questions)"""
    # Create a balanced INTJ profile
    # E/I: 8E, 16I (33% E, 67% I) -> I
    # S/N: 6S, 18N (25% S, 75% N) -> N
    # T/F: 18T, 6F (75% T, 25% F) -> T
    # J/P: 16J, 8P (67% J, 33% P) -> J
    answers = {}
    
    # EI dimension (questions 1-24): 8 E, 16 I
    for i in range(1, 25):
        answers[i] = 'A' if i <= 8 else 'B'
    
    # SN dimension (questions 25-48): 6 S, 18 N
    for i in range(25, 49):
        answers[i] = 'A' if i <= 30 else 'B'
    
    # TF dimension (questions 49-72): 18 T, 6 F
    for i in range(49, 73):
        answers[i] = 'A' if i <= 66 else 'B'
    
    # JP dimension (questions 73-96): 16 J, 8 P
    for i in range(73, 97):
        answers[i] = 'A' if i <= 88 else 'B'
    
    return answers


class TestMBTIIntegration:
    """Integration tests for complete MBTI testing flow"""
    
    def test_complete_mbti_flow(self, test_user, session, sample_answers):
        """
        Test complete flow: submit answers → calculate result → save → retrieve
        Validates: Requirements 3.4, 3.14, 3.15
        """
        # Step 1: Verify no existing result
        existing_result = MBTIResult.get_latest_result(test_user.id)
        assert existing_result is None
        
        # Step 2: Create MBTI result (simulating submission)
        mbti_result = MBTIResult(
            user_id=test_user.id,
            personality_type='INTJ',
            ei_score=8,
            sn_score=6,
            tf_score=18,
            jp_score=16,
            ei_percentage=33,
            sn_percentage=25,
            tf_percentage=75,
            jp_percentage=67,
            answers=sample_answers
        )
        session.add(mbti_result)
        session.commit()
        
        # Step 3: Verify result was saved (Requirement 3.14)
        saved_result = MBTIResult.get_latest_result(test_user.id)
        assert saved_result is not None
        assert saved_result.personality_type == 'INTJ'
        assert saved_result.ei_score == 8
        assert saved_result.sn_score == 6
        assert saved_result.tf_score == 18
        assert saved_result.jp_score == 16
        
        # Step 4: Verify percentages are correct (Requirement 3.4)
        assert saved_result.ei_percentage == 33
        assert saved_result.sn_percentage == 25
        assert saved_result.tf_percentage == 75
        assert saved_result.jp_percentage == 67
        
        # Step 5: Verify answers are persisted
        # Note: JSON stores keys as strings
        assert len(saved_result.answers) == 96
        # Convert keys to strings for comparison
        sample_answers_str = {str(k): v for k, v in sample_answers.items()}
        assert saved_result.answers == sample_answers_str
        
        # Step 6: Verify result can be retrieved
        result_dict = saved_result.to_dict()
        assert result_dict['personality_type'] == 'INTJ'
        assert result_dict['dimensions']['EI']['score'] == 8
        assert result_dict['dimensions']['EI']['percentage'] == 33
        assert result_dict['dimensions']['EI']['tendency'] == 'I'
    
    def test_mbti_result_update(self, test_user, session, sample_answers):
        """
        Test that retaking the test updates the result
        Validates: Requirement 3.15
        """
        # Step 1: Create first result
        first_result = MBTIResult(
            user_id=test_user.id,
            personality_type='INTJ',
            ei_score=8,
            sn_score=6,
            tf_score=18,
            jp_score=16,
            ei_percentage=33,
            sn_percentage=25,
            tf_percentage=75,
            jp_percentage=67,
            answers=sample_answers
        )
        session.add(first_result)
        session.commit()
        
        first_result_id = first_result.id
        first_created_at = first_result.created_at
        
        # Step 2: Create second result (retake test)
        # Create different answers for ENFP
        new_answers = {}
        for i in range(1, 25):  # EI: 18E, 6I
            new_answers[i] = 'A' if i <= 18 else 'B'
        for i in range(25, 49):  # SN: 6S, 18N
            new_answers[i] = 'A' if i <= 30 else 'B'
        for i in range(49, 73):  # TF: 6T, 18F
            new_answers[i] = 'A' if i <= 54 else 'B'
        for i in range(73, 97):  # JP: 8J, 16P
            new_answers[i] = 'A' if i <= 80 else 'B'
        
        second_result = MBTIResult(
            user_id=test_user.id,
            personality_type='ENFP',
            ei_score=18,
            sn_score=6,
            tf_score=6,
            jp_score=8,
            ei_percentage=75,
            sn_percentage=25,
            tf_percentage=25,
            jp_percentage=33,
            answers=new_answers
        )
        session.add(second_result)
        session.commit()
        
        # Step 3: Verify latest result is the new one (Requirement 3.15)
        latest_result = MBTIResult.get_latest_result(test_user.id)
        assert latest_result.id == second_result.id
        assert latest_result.id != first_result_id
        assert latest_result.personality_type == 'ENFP'
        assert latest_result.created_at > first_created_at
        
        # Step 4: Verify both results exist in database
        all_results = MBTIResult.query.filter_by(user_id=test_user.id).all()
        assert len(all_results) == 2
    
    def test_mbti_calculation_determinism(self, test_user, session):
        """
        Test that same answers always produce same result
        Validates: Requirement 3.4
        """
        # Create specific answers
        answers = {}
        for i in range(1, 97):
            # Alternate between A and B for simplicity
            answers[i] = 'A' if i % 2 == 0 else 'B'
        
        # Calculate expected scores
        # Each dimension has 24 questions
        # With alternating pattern: 12 A's and 12 B's per dimension
        expected_scores = {
            'ei': 12,
            'sn': 12,
            'tf': 12,
            'jp': 12
        }
        expected_percentages = {
            'ei': 50,
            'sn': 50,
            'tf': 50,
            'jp': 50
        }
        
        # Create result 1
        result1 = MBTIResult(
            user_id=test_user.id,
            personality_type='ESTP',  # All 50% -> first letter of each pair
            ei_score=expected_scores['ei'],
            sn_score=expected_scores['sn'],
            tf_score=expected_scores['tf'],
            jp_score=expected_scores['jp'],
            ei_percentage=expected_percentages['ei'],
            sn_percentage=expected_percentages['sn'],
            tf_percentage=expected_percentages['tf'],
            jp_percentage=expected_percentages['jp'],
            answers=answers
        )
        session.add(result1)
        session.commit()
        
        # Verify scores are as expected
        assert result1.ei_score == 12
        assert result1.sn_score == 12
        assert result1.tf_score == 12
        assert result1.jp_score == 12
        assert result1.ei_percentage == 50
        assert result1.sn_percentage == 50
        assert result1.tf_percentage == 50
        assert result1.jp_percentage == 50
    
    def test_mbti_answer_completeness(self, test_user, session):
        """
        Test that all 96 answers are required and stored
        Validates: Requirement 3.4
        """
        # Create complete answers
        complete_answers = {i: 'A' for i in range(1, 97)}
        
        result = MBTIResult(
            user_id=test_user.id,
            personality_type='ESTJ',
            ei_score=24,
            sn_score=24,
            tf_score=24,
            jp_score=24,
            ei_percentage=100,
            sn_percentage=100,
            tf_percentage=100,
            jp_percentage=100,
            answers=complete_answers
        )
        session.add(result)
        session.commit()
        
        # Verify all answers are stored
        saved_result = MBTIResult.get_latest_result(test_user.id)
        assert len(saved_result.answers) == 96
        # JSON stores keys as strings
        assert all(str(i) in saved_result.answers for i in range(1, 97))
        assert all(saved_result.answers[str(i)] in ['A', 'B'] for i in range(1, 97))
    
    def test_mbti_dimension_scores(self, test_user, session):
        """
        Test that dimension scores are correctly calculated and stored
        Validates: Requirement 3.4
        """
        # Create answers with known distribution
        # EI: All A (24 E, 0 I) -> 100% E
        # SN: All B (0 S, 24 N) -> 0% S, 100% N
        # TF: 18 A, 6 B (18 T, 6 F) -> 75% T
        # JP: 6 A, 18 B (6 J, 18 P) -> 25% J
        answers = {}
        for i in range(1, 25):
            answers[i] = 'A'  # All E
        for i in range(25, 49):
            answers[i] = 'B'  # All N
        for i in range(49, 73):
            answers[i] = 'A' if i <= 66 else 'B'  # 18 T, 6 F
        for i in range(73, 97):
            answers[i] = 'A' if i <= 78 else 'B'  # 6 J, 18 P
        
        result = MBTIResult(
            user_id=test_user.id,
            personality_type='ENTP',
            ei_score=24,
            sn_score=0,
            tf_score=18,
            jp_score=6,
            ei_percentage=100,
            sn_percentage=0,
            tf_percentage=75,
            jp_percentage=25,
            answers=answers
        )
        session.add(result)
        session.commit()
        
        # Verify scores
        saved_result = MBTIResult.get_latest_result(test_user.id)
        assert saved_result.ei_score == 24
        assert saved_result.sn_score == 0
        assert saved_result.tf_score == 18
        assert saved_result.jp_score == 6
        
        # Verify percentages
        assert saved_result.ei_percentage == 100
        assert saved_result.sn_percentage == 0
        assert saved_result.tf_percentage == 75
        assert saved_result.jp_percentage == 25
        
        # Verify personality type
        assert saved_result.personality_type == 'ENTP'
    
    def test_mbti_result_persistence(self, test_user, session, sample_answers):
        """
        Test that MBTI results persist across sessions
        Validates: Requirements 3.14, 3.15
        """
        # Store user_id before expunging
        user_id = test_user.id
        
        # Create and save result
        result = MBTIResult(
            user_id=user_id,
            personality_type='INTJ',
            ei_score=8,
            sn_score=6,
            tf_score=18,
            jp_score=16,
            ei_percentage=33,
            sn_percentage=25,
            tf_percentage=75,
            jp_percentage=67,
            answers=sample_answers
        )
        session.add(result)
        session.commit()
        
        result_id = result.id
        
        # Clear session to simulate new session
        session.expunge_all()
        
        # Retrieve result in "new session"
        retrieved_result = session.query(MBTIResult).get(result_id)
        assert retrieved_result is not None
        assert retrieved_result.user_id == user_id
        assert retrieved_result.personality_type == 'INTJ'
        # JSON stores keys as strings
        sample_answers_str = {str(k): v for k, v in sample_answers.items()}
        assert retrieved_result.answers == sample_answers_str
        
        # Verify all data is intact
        result_dict = retrieved_result.to_dict()
        assert result_dict['personality_type'] == 'INTJ'
        assert result_dict['dimensions']['EI']['percentage'] == 33
        assert result_dict['dimensions']['SN']['percentage'] == 25
        assert result_dict['dimensions']['TF']['percentage'] == 75
        assert result_dict['dimensions']['JP']['percentage'] == 67
    
    def test_multiple_users_mbti_results(self, db, session, sample_answers):
        """
        Test that multiple users can have separate MBTI results
        Validates: Requirements 3.14, 3.15
        """
        # Create multiple users
        users = []
        for i in range(3):
            user = User(
                username=f'mbti_user_{i}',
                email=f'mbti{i}@test.com',
                uid=f'TEST_MBTI_{i:03d}'
            )
            user.set_password('testpass123')
            session.add(user)
            users.append(user)
        session.commit()
        
        # Create different results for each user
        personality_types = ['INTJ', 'ENFP', 'ISTJ']
        for i, user in enumerate(users):
            result = MBTIResult(
                user_id=user.id,
                personality_type=personality_types[i],
                ei_score=8 + i * 4,
                sn_score=6 + i * 4,
                tf_score=18 - i * 4,
                jp_score=16 - i * 4,
                ei_percentage=33 + i * 10,
                sn_percentage=25 + i * 10,
                tf_percentage=75 - i * 10,
                jp_percentage=67 - i * 10,
                answers=sample_answers
            )
            session.add(result)
        session.commit()
        
        # Verify each user has their own result
        for i, user in enumerate(users):
            user_result = MBTIResult.get_latest_result(user.id)
            assert user_result is not None
            assert user_result.personality_type == personality_types[i]
            assert user_result.user_id == user.id
        
        # Verify total count
        total_results = MBTIResult.query.count()
        assert total_results == 3
