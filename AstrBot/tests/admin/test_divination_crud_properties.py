"""
占卜内容CRUD往返一致性属性测试
Feature: astryx-admin-system
Properties: 23, 24, 25
"""
import pytest
import json
import os
import tempfile
import shutil
from hypothesis import given, strategies as st, settings, HealthCheck
from flask import Flask
from app.admin.services.divination_admin_service import DivinationAdminService


@pytest.fixture
def app():
    """创建测试应用"""
    app = Flask(__name__)
    app.config['TESTING'] = True
    
    # 创建临时数据目录
    temp_dir = tempfile.mkdtemp()
    app.root_path = temp_dir
    data_dir = os.path.join(temp_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # 初始化测试数据文件
    mbti_data = {
        "EI": {
            "dimension": "精力来源倾向",
            "description": "测试描述",
            "questions": []
        },
        "SN": {
            "dimension": "认知方式倾向",
            "description": "测试描述",
            "questions": []
        },
        "TF": {
            "dimension": "决策方式倾向",
            "description": "测试描述",
            "questions": []
        },
        "JP": {
            "dimension": "生活方式倾向",
            "description": "测试描述",
            "questions": []
        }
    }
    
    with open(os.path.join(data_dir, 'mbti_questions.json'), 'w', encoding='utf-8') as f:
        json.dump(mbti_data, f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'tarot_cards.json'), 'w', encoding='utf-8') as f:
        json.dump([], f, ensure_ascii=False, indent=2)
    
    with open(os.path.join(data_dir, 'bazi_interpretations.json'), 'w', encoding='utf-8') as f:
        json.dump({}, f, ensure_ascii=False, indent=2)
    
    yield app
    
    # 清理临时目录
    shutil.rmtree(temp_dir, ignore_errors=True)


class TestMBTIQuestionCRUD:
    """
    属性 23：MBTI题目CRUD往返一致性
    Feature: astryx-admin-system, Property 23: MBTI题目CRUD往返一致性
    
    验证需求：5.1
    """
    
    @settings(
        max_examples=30, 
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        dimension=st.sampled_from(['EI', 'SN', 'TF', 'JP']),
        question=st.text(min_size=5, max_size=200),
        option_a=st.text(min_size=3, max_size=100),
        option_b=st.text(min_size=3, max_size=100)
    )
    def test_mbti_question_crud_roundtrip(self, app, dimension, question, option_a, option_b):
        """
        属性 23：MBTI题目CRUD往返一致性
        
        对于任何MBTI题目，创建后应该能够读取，更新后应该反映变化，删除后查询不应返回
        """
        with app.app_context():
            # 1. 创建题目
            new_question, error = DivinationAdminService.create_mbti_question(
                dimension=dimension,
                question=question,
                option_a=option_a,
                option_b=option_b
            )
            
            assert error is None, f"创建题目失败: {error}"
            assert new_question is not None
            assert new_question['question'] == question
            assert new_question['option_a'] == option_a
            assert new_question['option_b'] == option_b
            question_id = new_question['id']
            
            # 2. 读取题目
            questions_data, error = DivinationAdminService.get_mbti_questions()
            assert error is None
            assert dimension in questions_data
            
            found_question = None
            for q in questions_data[dimension]['questions']:
                if q['id'] == question_id:
                    found_question = q
                    break
            
            assert found_question is not None, "创建的题目无法读取"
            assert found_question['question'] == question
            assert found_question['option_a'] == option_a
            assert found_question['option_b'] == option_b
            
            # 3. 更新题目
            new_question_text = question + " (updated)"
            success, error = DivinationAdminService.update_mbti_question(
                dimension=dimension,
                question_id=question_id,
                question=new_question_text
            )
            
            assert success is True, f"更新题目失败: {error}"
            
            # 验证更新
            questions_data, error = DivinationAdminService.get_mbti_questions()
            assert error is None
            
            updated_question = None
            for q in questions_data[dimension]['questions']:
                if q['id'] == question_id:
                    updated_question = q
                    break
            
            assert updated_question is not None
            assert updated_question['question'] == new_question_text
            
            # 4. 删除题目
            success, error = DivinationAdminService.delete_mbti_question(
                dimension=dimension,
                question_id=question_id
            )
            
            assert success is True, f"删除题目失败: {error}"
            
            # 验证删除
            questions_data, error = DivinationAdminService.get_mbti_questions()
            assert error is None
            
            deleted_question = None
            for q in questions_data[dimension]['questions']:
                if q['id'] == question_id:
                    deleted_question = q
                    break
            
            assert deleted_question is None, "删除的题目仍然存在"


class TestTarotCardCRUD:
    """
    属性 24：塔罗牌CRUD往返一致性
    Feature: astryx-admin-system, Property 24: 塔罗牌CRUD往返一致性
    
    验证需求：5.2
    """
    
    @settings(
        max_examples=30, 
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        name=st.text(min_size=3, max_size=50),
        upright_meaning=st.text(min_size=10, max_size=200),
        reversed_meaning=st.text(min_size=10, max_size=200),
        keywords=st.lists(st.text(min_size=2, max_size=20), min_size=1, max_size=5)
    )
    def test_tarot_card_crud_roundtrip(self, app, name, upright_meaning, 
                                       reversed_meaning, keywords):
        """
        属性 24：塔罗牌CRUD往返一致性
        
        对于任何塔罗牌卡，创建后应该能够读取，更新后应该反映变化，删除后查询不应返回
        """
        with app.app_context():
            # 1. 创建塔罗牌
            new_card, error = DivinationAdminService.create_tarot_card(
                name=name,
                upright_meaning=upright_meaning,
                reversed_meaning=reversed_meaning,
                keywords=keywords,
                image_url="https://example.com/card.jpg"
            )
            
            assert error is None, f"创建塔罗牌失败: {error}"
            assert new_card is not None
            assert new_card['name'] == name
            assert new_card['upright_meaning'] == upright_meaning
            assert new_card['reversed_meaning'] == reversed_meaning
            assert new_card['keywords'] == keywords
            card_id = new_card['id']
            
            # 2. 读取塔罗牌
            cards, error = DivinationAdminService.get_tarot_cards()
            assert error is None
            
            found_card = None
            for card in cards:
                if card.get('id') == card_id:
                    found_card = card
                    break
            
            assert found_card is not None, "创建的塔罗牌无法读取"
            assert found_card['name'] == name
            assert found_card['upright_meaning'] == upright_meaning
            
            # 3. 更新塔罗牌
            new_name = name + " (updated)"
            success, error = DivinationAdminService.update_tarot_card(
                card_id=card_id,
                name=new_name
            )
            
            assert success is True, f"更新塔罗牌失败: {error}"
            
            # 验证更新
            cards, error = DivinationAdminService.get_tarot_cards()
            assert error is None
            
            updated_card = None
            for card in cards:
                if card.get('id') == card_id:
                    updated_card = card
                    break
            
            assert updated_card is not None
            assert updated_card['name'] == new_name
            
            # 4. 删除塔罗牌
            success, error = DivinationAdminService.delete_tarot_card(card_id=card_id)
            
            assert success is True, f"删除塔罗牌失败: {error}"
            
            # 验证删除
            cards, error = DivinationAdminService.get_tarot_cards()
            assert error is None
            
            deleted_card = None
            for card in cards:
                if card.get('id') == card_id:
                    deleted_card = card
                    break
            
            assert deleted_card is None, "删除的塔罗牌仍然存在"


class TestBaziInterpretationCRUD:
    """
    属性 25：八字内容CRUD往返一致性
    Feature: astryx-admin-system, Property 25: 八字内容CRUD往返一致性
    
    验证需求：5.3
    """
    
    @settings(
        max_examples=30, 
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        key=st.text(min_size=2, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        interpretation=st.text(min_size=10, max_size=500)
    )
    def test_bazi_interpretation_crud_roundtrip(self, app, key, interpretation):
        """
        属性 25：八字内容CRUD往返一致性
        
        对于任何八字解读内容，创建后应该能够读取，更新后应该反映变化，删除后查询不应返回
        """
        with app.app_context():
            # 1. 创建八字解读
            success, error = DivinationAdminService.create_bazi_interpretation(
                key=key,
                interpretation=interpretation
            )
            
            assert success is True, f"创建八字解读失败: {error}"
            
            # 2. 读取八字解读
            interpretations, error = DivinationAdminService.get_bazi_interpretations()
            assert error is None
            assert key in interpretations
            assert interpretations[key] == interpretation
            
            # 3. 更新八字解读
            new_interpretation = interpretation + " (updated)"
            success, error = DivinationAdminService.update_bazi_interpretation(
                key=key,
                interpretation=new_interpretation
            )
            
            assert success is True, f"更新八字解读失败: {error}"
            
            # 验证更新
            interpretations, error = DivinationAdminService.get_bazi_interpretations()
            assert error is None
            assert key in interpretations
            assert interpretations[key] == new_interpretation
            
            # 4. 删除八字解读
            success, error = DivinationAdminService.delete_bazi_interpretation(key=key)
            
            assert success is True, f"删除八字解读失败: {error}"
            
            # 验证删除
            interpretations, error = DivinationAdminService.get_bazi_interpretations()
            assert error is None
            assert key not in interpretations, "删除的八字解读仍然存在"
