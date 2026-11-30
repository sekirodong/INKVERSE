"""
塔罗牌 API 路由
提供塔罗牌数据接口
"""
from flask import Blueprint, jsonify
import json
import os

tarot_bp = Blueprint('tarot', __name__)

# 塔罗牌数据缓存
_tarot_cards_cache = None

def load_tarot_cards():
    """加载塔罗牌数据"""
    global _tarot_cards_cache
    
    if _tarot_cards_cache is not None:
        return _tarot_cards_cache
    
    # 使用 current_app.root_path 构建数据文件路径，避免硬编码
    from flask import current_app
    possible_paths = [
        os.path.join(current_app.root_path, 'data', 'tarot_cards.json'),
        os.path.join(current_app.root_path, '..', '..', 'AstrBotUI', 'vue-app', 'public', 'tarot', 'cards.json'),
    ]
    
    for path in possible_paths:
        abs_path = os.path.abspath(path)
        if os.path.exists(abs_path):
            try:
                with open(abs_path, 'r', encoding='utf-8') as f:
                    _tarot_cards_cache = json.load(f)
                    return _tarot_cards_cache
            except Exception as e:
                print(f"Error loading tarot cards from {abs_path}: {e}")
                continue
    
    # 如果找不到文件，返回空数组
    return []

@tarot_bp.route('/cards', methods=['GET'])
def get_cards():
    """
    获取所有塔罗牌数据
    
    Returns:
        JSON: 包含所有塔罗牌的数组
    """
    try:
        cards = load_tarot_cards()
        return jsonify(cards), 200
    except Exception as e:
        return jsonify({
            'error': 'Failed to load tarot cards',
            'message': str(e)
        }), 500

@tarot_bp.route('/cards/<int:card_id>', methods=['GET'])
def get_card(card_id):
    """
    获取单张塔罗牌数据
    
    Args:
        card_id: 塔罗牌 ID (0-77)
        
    Returns:
        JSON: 单张塔罗牌数据
    """
    try:
        cards = load_tarot_cards()
        
        if 0 <= card_id < len(cards):
            return jsonify(cards[card_id]), 200
        else:
            return jsonify({
                'error': 'Card not found',
                'message': f'Card ID {card_id} is out of range (0-{len(cards)-1})'
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': 'Failed to load tarot card',
            'message': str(e)
        }), 500

@tarot_bp.route('/cards/random', methods=['GET'])
def get_random_card():
    """
    获取随机塔罗牌
    
    Returns:
        JSON: 随机选择的塔罗牌数据
    """
    try:
        import random
        cards = load_tarot_cards()
        
        if cards:
            random_card = random.choice(cards)
            return jsonify(random_card), 200
        else:
            return jsonify({
                'error': 'No cards available',
                'message': 'Tarot cards data is empty'
            }), 404
            
    except Exception as e:
        return jsonify({
            'error': 'Failed to get random card',
            'message': str(e)
        }), 500
