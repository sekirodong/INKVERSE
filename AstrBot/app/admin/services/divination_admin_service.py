"""
占卜系统管理服务
管理MBTI题库、塔罗牌、八字解读和占卜订单
"""
import json
import csv
import io
import os
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from flask import current_app
from app.extensions import db
from app.models.mbti_result import MBTIResult
from app.models.fortune_record import FortuneRecord


class DivinationAdminService:
    """占卜系统管理服务"""
    
    # ========================================================================
    # MBTI题库管理
    # ========================================================================
    
    @staticmethod
    def get_mbti_questions(page: int = 1, page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        获取MBTI题目列表（分页）
        
        Args:
            page: 页码
            page_size: 每页数量
            
        Returns:
            (questions_list, total): 题目列表和总数
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'mbti_questions.json')
            
            if not os.path.exists(data_path):
                return [], 0
            
            with open(data_path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
            
            # 将所有维度的题目合并为列表
            all_questions = []
            for dimension, data in questions_data.items():
                for q in data.get('questions', []):
                    question_dict = {
                        'id': q['id'],
                        'dimension': dimension,
                        'question_text': q['question'],
                        'option_a': q['option_a'],
                        'option_b': q['option_b'],
                        'direction': data.get('direction', 'A')
                    }
                    all_questions.append(question_dict)
            
            # 分页
            total = len(all_questions)
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            paginated_questions = all_questions[start_idx:end_idx]
            
            return paginated_questions, total
        except Exception as e:
            current_app.logger.error(f"Error getting MBTI questions: {e}")
            return [], 0
    
    @staticmethod
    def create_mbti_question(data: Dict) -> Dict:
        """
        创建新的MBTI题目
        
        Args:
            data: 包含 question_text, option_a, option_b, dimension, direction 的字典
            
        Returns:
            新题目字典
        """
        dimension = data['dimension']
        question_text = data['question_text']
        option_a = data['option_a']
        option_b = data['option_b']
        
        new_question, error = DivinationAdminService._create_mbti_question_internal(
            dimension, question_text, option_a, option_b
        )
        
        if error:
            raise ValueError(error)
        
        return {
            'id': new_question['id'],
            'dimension': dimension,
            'question_text': new_question['question'],
            'option_a': new_question['option_a'],
            'option_b': new_question['option_b'],
            'direction': data.get('direction', 'A')
        }
    
    @staticmethod
    def update_mbti_question(question_id: int, data: Dict) -> Optional[Dict]:
        """
        更新MBTI题目
        
        Args:
            question_id: 题目ID
            data: 更新数据
            
        Returns:
            更新后的题目字典，如果不存在返回 None
        """
        # 需要知道题目属于哪个维度
        all_questions, _ = DivinationAdminService.get_mbti_questions(1, 10000)
        
        target_question = None
        for q in all_questions:
            if q['id'] == question_id:
                target_question = q
                break
        
        if not target_question:
            return None
        
        dimension = data.get('dimension', target_question['dimension'])
        question_text = data.get('question_text')
        option_a = data.get('option_a')
        option_b = data.get('option_b')
        
        success, error = DivinationAdminService._update_mbti_question_internal(
            dimension, question_id, question_text, option_a, option_b
        )
        
        if not success:
            raise ValueError(error)
        
        return {
            'id': question_id,
            'dimension': dimension,
            'question_text': question_text or target_question['question_text'],
            'option_a': option_a or target_question['option_a'],
            'option_b': option_b or target_question['option_b'],
            'direction': data.get('direction', target_question.get('direction', 'A'))
        }
    
    @staticmethod
    def delete_mbti_question(question_id: int) -> bool:
        """
        删除MBTI题目
        
        Args:
            question_id: 题目ID
            
        Returns:
            是否成功
        """
        # 需要知道题目属于哪个维度
        all_questions, _ = DivinationAdminService.get_mbti_questions(1, 10000)
        
        target_question = None
        for q in all_questions:
            if q['id'] == question_id:
                target_question = q
                break
        
        if not target_question:
            return False
        
        success, error = DivinationAdminService._delete_mbti_question_internal(
            target_question['dimension'], question_id
        )
        
        return success
    
    @staticmethod
    def _update_mbti_question_internal(dimension: str, question_id: int, 
                            question: str = None, option_a: str = None, 
                            option_b: str = None) -> Tuple[bool, Optional[str]]:
        """
        更新MBTI题目
        
        Args:
            dimension: 维度 (EI, SN, TF, JP)
            question_id: 题目ID
            question: 题目文本
            option_a: 选项A
            option_b: 选项B
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'mbti_questions.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
            
            # 验证维度
            if dimension not in questions_data:
                return False, f"Invalid dimension: {dimension}"
            
            # 查找并更新题目
            questions = questions_data[dimension]['questions']
            question_found = False
            
            for q in questions:
                if q['id'] == question_id:
                    if question is not None:
                        q['question'] = question
                    if option_a is not None:
                        q['option_a'] = option_a
                    if option_b is not None:
                        q['option_b'] = option_b
                    question_found = True
                    break
            
            if not question_found:
                return False, f"Question {question_id} not found in dimension {dimension}"
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def _create_mbti_question_internal(dimension: str, question: str, 
                            option_a: str, option_b: str) -> Tuple[Optional[Dict], Optional[str]]:
        """
        创建新的MBTI题目
        
        Args:
            dimension: 维度 (EI, SN, TF, JP)
            question: 题目文本
            option_a: 选项A
            option_b: 选项B
            
        Returns:
            (question_dict, error): 新题目字典或错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'mbti_questions.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
            
            # 验证维度
            if dimension not in questions_data:
                return None, f"Invalid dimension: {dimension}"
            
            # 获取新ID
            questions = questions_data[dimension]['questions']
            max_id = max([q['id'] for q in questions]) if questions else 0
            new_id = max_id + 1
            
            # 创建新题目
            new_question = {
                'id': new_id,
                'question': question,
                'option_a': option_a,
                'option_b': option_b
            }
            
            questions.append(new_question)
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, ensure_ascii=False, indent=2)
            
            return new_question, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def _delete_mbti_question_internal(dimension: str, question_id: int) -> Tuple[bool, Optional[str]]:
        """
        删除MBTI题目
        
        Args:
            dimension: 维度 (EI, SN, TF, JP)
            question_id: 题目ID
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'mbti_questions.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
            
            # 验证维度
            if dimension not in questions_data:
                return False, f"Invalid dimension: {dimension}"
            
            # 删除题目
            questions = questions_data[dimension]['questions']
            original_length = len(questions)
            questions_data[dimension]['questions'] = [q for q in questions if q['id'] != question_id]
            
            if len(questions_data[dimension]['questions']) == original_length:
                return False, f"Question {question_id} not found in dimension {dimension}"
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    # ========================================================================
    # 塔罗牌管理
    # ========================================================================
    
    @staticmethod
    def get_tarot_cards(page: int = 1, page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        获取塔罗牌列表（分页）
        
        Args:
            page: 页码
            page_size: 每页数量
            
        Returns:
            (cards_list, total): 塔罗牌列表和总数
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards.json')
            
            if not os.path.exists(data_path):
                return [], 0
            
            with open(data_path, 'r', encoding='utf-8') as f:
                cards = json.load(f)
            
            # 分页
            total = len(cards)
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            paginated_cards = cards[start_idx:end_idx]
            
            return paginated_cards, total
        except Exception as e:
            current_app.logger.error(f"Error getting tarot cards: {e}")
            return [], 0
    
    @staticmethod
    def create_tarot_card(data: Dict) -> Dict:
        """
        创建新的塔罗牌
        
        Args:
            data: 包含 name, upright_meaning, reversed_meaning 的字典
            
        Returns:
            新牌字典
        """
        name = data['name']
        upright_meaning = data['upright_meaning']
        reversed_meaning = data['reversed_meaning']
        keywords = data.get('keywords', [])
        image_url = data.get('image_url')
        
        new_card, error = DivinationAdminService._create_tarot_card_internal(
            name, upright_meaning, reversed_meaning, keywords, image_url
        )
        
        if error:
            raise ValueError(error)
        
        return new_card
    
    @staticmethod
    def update_tarot_card(card_id: int, data: Dict) -> Optional[Dict]:
        """
        更新塔罗牌
        
        Args:
            card_id: 牌ID
            data: 更新数据
            
        Returns:
            更新后的牌字典，如果不存在返回 None
        """
        name = data.get('name')
        upright_meaning = data.get('upright_meaning')
        reversed_meaning = data.get('reversed_meaning')
        keywords = data.get('keywords')
        image_url = data.get('image_url')
        
        success, error = DivinationAdminService._update_tarot_card_internal(
            card_id, name, upright_meaning, reversed_meaning, keywords, image_url
        )
        
        if not success:
            if error and 'not found' in error:
                return None
            raise ValueError(error)
        
        # 返回更新后的数据
        cards, _ = DivinationAdminService.get_tarot_cards(1, 10000)
        for card in cards:
            if card.get('id') == card_id:
                return card
        
        return None
    
    @staticmethod
    def delete_tarot_card(card_id: int) -> bool:
        """
        删除塔罗牌
        
        Args:
            card_id: 牌ID
            
        Returns:
            是否成功
        """
        success, error = DivinationAdminService._delete_tarot_card_internal(card_id)
        return success
    
    @staticmethod
    def _update_tarot_card_internal(card_id: int, name: str = None, 
                         upright_meaning: str = None, 
                         reversed_meaning: str = None,
                         keywords: List[str] = None,
                         image_url: str = None) -> Tuple[bool, Optional[str]]:
        """
        更新塔罗牌
        
        Args:
            card_id: 牌ID
            name: 牌名
            upright_meaning: 正位含义
            reversed_meaning: 逆位含义
            keywords: 关键词列表
            image_url: 图片URL
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                cards = json.load(f)
            
            # 查找并更新牌
            card_found = False
            for card in cards:
                if card.get('id') == card_id:
                    if name is not None:
                        card['name'] = name
                    if upright_meaning is not None:
                        card['upright_meaning'] = upright_meaning
                    if reversed_meaning is not None:
                        card['reversed_meaning'] = reversed_meaning
                    if keywords is not None:
                        card['keywords'] = keywords
                    if image_url is not None:
                        card['image_url'] = image_url
                    card_found = True
                    break
            
            if not card_found:
                return False, f"Tarot card {card_id} not found"
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(cards, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def _create_tarot_card_internal(name: str, upright_meaning: str, 
                         reversed_meaning: str, keywords: List[str],
                         image_url: str = None) -> Tuple[Optional[Dict], Optional[str]]:
        """
        创建新的塔罗牌
        
        Args:
            name: 牌名
            upright_meaning: 正位含义
            reversed_meaning: 逆位含义
            keywords: 关键词列表
            image_url: 图片URL
            
        Returns:
            (card_dict, error): 新牌字典或错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards.json')
            
            # 读取现有数据
            if os.path.exists(data_path):
                with open(data_path, 'r', encoding='utf-8') as f:
                    cards = json.load(f)
            else:
                cards = []
            
            # 获取新ID
            max_id = max([card.get('id', 0) for card in cards]) if cards else 0
            new_id = max_id + 1
            
            # 创建新牌
            new_card = {
                'id': new_id,
                'name': name,
                'upright_meaning': upright_meaning,
                'reversed_meaning': reversed_meaning,
                'keywords': keywords,
                'image_url': image_url
            }
            
            cards.append(new_card)
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(cards, f, ensure_ascii=False, indent=2)
            
            return new_card, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def _delete_tarot_card_internal(card_id: int) -> Tuple[bool, Optional[str]]:
        """
        删除塔罗牌
        
        Args:
            card_id: 牌ID
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                cards = json.load(f)
            
            # 删除牌
            original_length = len(cards)
            cards = [card for card in cards if card.get('id') != card_id]
            
            if len(cards) == original_length:
                return False, f"Tarot card {card_id} not found"
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(cards, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    # ========================================================================
    # 八字解读管理
    # ========================================================================
    
    @staticmethod
    def get_bazi_content(page: int = 1, page_size: int = 20, 
                        element_type: str = None) -> Tuple[List[Dict], int]:
        """
        获取八字解读内容列表（分页）
        
        Args:
            page: 页码
            page_size: 每页数量
            element_type: 元素类型（可选）
            
        Returns:
            (content_list, total): 解读内容列表和总数
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'bazi_interpretations.json')
            
            if not os.path.exists(data_path):
                return [], 0
            
            with open(data_path, 'r', encoding='utf-8') as f:
                interpretations = json.load(f)
            
            # 转换为列表格式
            content_list = []
            for idx, (key, interpretation) in enumerate(interpretations.items(), 1):
                # 尝试解析 key 来确定 element_type
                # 假设 key 格式为 "天干_地支" 或类似
                parts = key.split('_')
                elem_type = parts[0] if parts else 'unknown'
                
                content_dict = {
                    'id': idx,
                    'element_type': elem_type,
                    'element_value': key,
                    'interpretation': interpretation
                }
                
                # 应用过滤
                if element_type is None or elem_type == element_type:
                    content_list.append(content_dict)
            
            # 分页
            total = len(content_list)
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            paginated_content = content_list[start_idx:end_idx]
            
            return paginated_content, total
        except Exception as e:
            current_app.logger.error(f"Error getting bazi content: {e}")
            return [], 0
    
    @staticmethod
    def create_bazi_content(data: Dict) -> Dict:
        """
        创建八字解读内容
        
        Args:
            data: 包含 element_type, element_value, interpretation 的字典
            
        Returns:
            创建的内容字典
        """
        element_value = data['element_value']
        interpretation = data['interpretation']
        
        success, error = DivinationAdminService.create_bazi_interpretation(
            element_value, interpretation
        )
        
        if not success:
            raise ValueError(error)
        
        return {
            'element_type': data.get('element_type', 'unknown'),
            'element_value': element_value,
            'interpretation': interpretation
        }
    
    @staticmethod
    def update_bazi_content(content_id: int, data: Dict) -> Optional[Dict]:
        """
        更新八字解读内容
        
        Args:
            content_id: 内容ID
            data: 更新数据
            
        Returns:
            更新后的内容字典，如果不存在返回 None
        """
        # 由于我们使用 key-value 存储，需要先获取所有内容找到对应的 key
        all_content, _ = DivinationAdminService.get_bazi_content(1, 10000)
        
        target_content = None
        for content in all_content:
            if content['id'] == content_id:
                target_content = content
                break
        
        if not target_content:
            return None
        
        # 更新
        element_value = data.get('element_value', target_content['element_value'])
        interpretation = data.get('interpretation', target_content['interpretation'])
        
        success, error = DivinationAdminService.update_bazi_interpretation(
            element_value, interpretation
        )
        
        if not success:
            raise ValueError(error)
        
        return {
            'id': content_id,
            'element_type': data.get('element_type', target_content['element_type']),
            'element_value': element_value,
            'interpretation': interpretation
        }
    
    @staticmethod
    def delete_bazi_content(content_id: int) -> bool:
        """
        删除八字解读内容
        
        Args:
            content_id: 内容ID
            
        Returns:
            是否成功
        """
        # 获取所有内容找到对应的 key
        all_content, _ = DivinationAdminService.get_bazi_content(1, 10000)
        
        target_content = None
        for content in all_content:
            if content['id'] == content_id:
                target_content = content
                break
        
        if not target_content:
            return False
        
        success, error = DivinationAdminService.delete_bazi_interpretation(
            target_content['element_value']
        )
        
        return success
    
    @staticmethod
    def get_bazi_interpretations() -> Tuple[Optional[Dict], Optional[str]]:
        """
        获取所有八字解读
        
        Returns:
            (interpretations_dict, error): 解读字典或错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'bazi_interpretations.json')
            
            if not os.path.exists(data_path):
                return None, "Bazi interpretations file not found"
            
            with open(data_path, 'r', encoding='utf-8') as f:
                interpretations = json.load(f)
            
            return interpretations, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def update_bazi_interpretation(key: str, interpretation: str) -> Tuple[bool, Optional[str]]:
        """
        更新八字解读
        
        Args:
            key: 解读键（如天干地支组合）
            interpretation: 解读文本
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'bazi_interpretations.json')
            
            # 读取现有数据
            if os.path.exists(data_path):
                with open(data_path, 'r', encoding='utf-8') as f:
                    interpretations = json.load(f)
            else:
                interpretations = {}
            
            # 更新解读
            interpretations[key] = interpretation
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(interpretations, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def create_bazi_interpretation(key: str, interpretation: str) -> Tuple[bool, Optional[str]]:
        """
        创建八字解读
        
        Args:
            key: 解读键（如天干地支组合）
            interpretation: 解读文本
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        return DivinationAdminService.update_bazi_interpretation(key, interpretation)
    
    @staticmethod
    def delete_bazi_interpretation(key: str) -> Tuple[bool, Optional[str]]:
        """
        删除八字解读
        
        Args:
            key: 解读键
            
        Returns:
            (success, error): 是否成功和错误信息
        """
        try:
            data_path = os.path.join(current_app.root_path, 'data', 'bazi_interpretations.json')
            
            # 读取现有数据
            with open(data_path, 'r', encoding='utf-8') as f:
                interpretations = json.load(f)
            
            # 删除解读
            if key not in interpretations:
                return False, f"Bazi interpretation '{key}' not found"
            
            del interpretations[key]
            
            # 写回文件
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(interpretations, f, ensure_ascii=False, indent=2)
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    # ========================================================================
    # 占卜订单查询
    # ========================================================================
    
    @staticmethod
    def query_tarot_orders(user_id: int = None, start_time: datetime = None,
                          end_time: datetime = None, page: int = 1,
                          page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        查询塔罗牌订单
        
        Args:
            user_id: 用户ID（可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            page: 页码
            page_size: 每页数量
            
        Returns:
            (orders_list, total): 订单列表和总数
        """
        # 塔罗牌订单暂时返回空列表
        # TODO: 实现塔罗牌订单查询
        return [], 0
    
    @staticmethod
    def query_bazi_orders(user_id: int = None, start_time: datetime = None,
                         end_time: datetime = None, page: int = 1,
                         page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        查询八字订单
        
        Args:
            user_id: 用户ID（可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            page: 页码
            page_size: 每页数量
            
        Returns:
            (orders_list, total): 订单列表和总数
        """
        # 八字订单暂时返回空列表
        # TODO: 实现八字订单查询
        return [], 0
    
    @staticmethod
    def query_mbti_orders(user_id: int = None, start_time: datetime = None,
                         end_time: datetime = None, page: int = 1,
                         page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        查询MBTI订单
        
        Args:
            user_id: 用户ID（可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            page: 页码
            page_size: 每页数量
            
        Returns:
            (orders_list, total): 订单列表和总数
        """
        query = MBTIResult.query
        
        # 应用过滤条件
        if user_id is not None:
            query = query.filter(MBTIResult.user_id == user_id)
        if start_time is not None:
            query = query.filter(MBTIResult.created_at >= start_time)
        if end_time is not None:
            query = query.filter(MBTIResult.created_at <= end_time)
        
        # 获取总数
        total = query.count()
        
        # 分页查询
        results = query.order_by(MBTIResult.created_at.desc())\
            .offset((page - 1) * page_size)\
            .limit(page_size)\
            .all()
        
        # 转换为字典
        orders = []
        for result in results:
            order_dict = result.to_dict()
            order_dict['user_id'] = result.user_id
            order_dict['divination_type'] = 'MBTI'
            orders.append(order_dict)
        
        return orders, total
    
    @staticmethod
    def query_fortune_orders(user_id: int = None, start_time: datetime = None,
                            end_time: datetime = None, page: int = 1,
                            page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        查询抽签订单
        
        Args:
            user_id: 用户ID（可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            page: 页码
            page_size: 每页数量
            
        Returns:
            (orders_list, total): 订单列表和总数
        """
        query = FortuneRecord.query
        
        # 应用过滤条件
        if user_id is not None:
            query = query.filter(FortuneRecord.user_id == user_id)
        if start_time is not None:
            query = query.filter(FortuneRecord.created_at >= start_time)
        if end_time is not None:
            query = query.filter(FortuneRecord.created_at <= end_time)
        
        # 获取总数
        total = query.count()
        
        # 分页查询
        results = query.order_by(FortuneRecord.created_at.desc())\
            .offset((page - 1) * page_size)\
            .limit(page_size)\
            .all()
        
        # 转换为字典
        orders = []
        for result in results:
            order_dict = result.to_dict()
            order_dict['user_id'] = result.user_id
            order_dict['divination_type'] = 'Fortune'
            orders.append(order_dict)
        
        return orders, total
    
    @staticmethod
    def query_all_orders(user_id: int = None, divination_type: str = None,
                        start_time: datetime = None, end_time: datetime = None,
                        page: int = 1, page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        查询所有占卜订单
        
        Args:
            user_id: 用户ID（可选）
            divination_type: 占卜类型（MBTI/Fortune，可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            page: 页码
            page_size: 每页数量
            
        Returns:
            (orders_list, total): 订单列表和总数
        """
        if divination_type == 'MBTI':
            return DivinationAdminService.query_mbti_orders(
                user_id, start_time, end_time, page, page_size
            )
        elif divination_type == 'Fortune':
            return DivinationAdminService.query_fortune_orders(
                user_id, start_time, end_time, page, page_size
            )
        else:
            # 查询所有类型
            mbti_orders, mbti_total = DivinationAdminService.query_mbti_orders(
                user_id, start_time, end_time, 1, 10000  # 获取所有
            )
            fortune_orders, fortune_total = DivinationAdminService.query_fortune_orders(
                user_id, start_time, end_time, 1, 10000  # 获取所有
            )
            
            # 合并并排序
            all_orders = mbti_orders + fortune_orders
            all_orders.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            
            # 分页
            total = len(all_orders)
            start_idx = (page - 1) * page_size
            end_idx = start_idx + page_size
            paginated_orders = all_orders[start_idx:end_idx]
            
            return paginated_orders, total
    
    # ========================================================================
    # CSV导出
    # ========================================================================
    
    @staticmethod
    def export_orders_csv(filters: Dict) -> str:
        """
        导出占卜订单为CSV
        
        Args:
            filters: 过滤条件字典
                - user_id: 用户ID
                - divination_type: 占卜类型
                - start_time: 开始时间
                - end_time: 结束时间
                
        Returns:
            csv_content: CSV内容字符串
        """
        # 查询所有订单（不分页）
        orders, _ = DivinationAdminService.query_all_orders(
            user_id=filters.get('user_id'),
            divination_type=filters.get('divination_type'),
            start_time=filters.get('start_time'),
            end_time=filters.get('end_time'),
            page=1,
            page_size=100000  # 获取所有
        )
        
        # 创建CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 写入表头
        writer.writerow([
            'ID', 'User ID', 'Divination Type', 'Result', 'Created At'
        ])
        
        # 写入数据
        for order in orders:
            divination_type = order.get('divination_type', '')
            
            if divination_type == 'MBTI':
                result = order.get('personality_type', '')
            elif divination_type == 'Fortune':
                result = order.get('title', '')
            else:
                result = ''
            
            writer.writerow([
                order.get('id', ''),
                order.get('user_id', ''),
                divination_type,
                result,
                order.get('created_at', '')
            ])
        
        return output.getvalue()
