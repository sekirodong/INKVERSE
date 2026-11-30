"""
占卜系统管理API路由
Feature: astryx-admin-system
Task: 8.4
"""
from flask import Blueprint, request, jsonify, make_response
from app.admin.services.divination_admin_service import DivinationAdminService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response

divination_bp = Blueprint('admin_divination', __name__, url_prefix='/api/admin/divination')


# ==================== MBTI题库管理 ====================

@divination_bp.route('/mbti/questions', methods=['GET'])
@require_permission('divination:read')
def get_mbti_questions():
    """获取MBTI题库列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        questions, total = DivinationAdminService.get_mbti_questions(page, page_size)
        
        return make_success_response({
            'items': questions,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/mbti/questions', methods=['POST'])
@require_permission('divination:create')
@audit_log('create', 'mbti_question')
def create_mbti_question():
    """创建MBTI题目"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['question_text', 'option_a', 'option_b', 'dimension', 'direction']
        for field in required_fields:
            if field not in data:
                return make_error_response(f'缺少必需字段: {field}', 400)
        
        question = DivinationAdminService.create_mbti_question(data)
        return make_success_response(question, message='MBTI题目创建成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/mbti/questions/<int:question_id>', methods=['PUT'])
@require_permission('divination:update')
@audit_log('update', 'mbti_question')
def update_mbti_question(question_id):
    """更新MBTI题目"""
    try:
        data = request.get_json()
        question = DivinationAdminService.update_mbti_question(question_id, data)
        
        if not question:
            return make_error_response('题目不存在', 404)
        
        return make_success_response(question, message='MBTI题目更新成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/mbti/questions/<int:question_id>', methods=['DELETE'])
@require_permission('divination:delete')
@audit_log('delete', 'mbti_question')
def delete_mbti_question(question_id):
    """删除MBTI题目"""
    try:
        success = DivinationAdminService.delete_mbti_question(question_id)
        
        if not success:
            return make_error_response('题目不存在', 404)
        
        return make_success_response(message='MBTI题目删除成功')
    except Exception as e:
        return make_error_response(str(e), 500)


# ==================== 塔罗牌管理 ====================

@divination_bp.route('/tarot/cards', methods=['GET'])
@require_permission('divination:read')
def get_tarot_cards():
    """获取塔罗牌列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        cards, total = DivinationAdminService.get_tarot_cards(page, page_size)
        
        return make_success_response({
            'items': cards,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/tarot/cards', methods=['POST'])
@require_permission('divination:create')
@audit_log('create', 'tarot_card')
def create_tarot_card():
    """创建塔罗牌"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['name', 'upright_meaning', 'reversed_meaning']
        for field in required_fields:
            if field not in data:
                return make_error_response(f'缺少必需字段: {field}', 400)
        
        card = DivinationAdminService.create_tarot_card(data)
        return make_success_response(card, message='塔罗牌创建成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/tarot/cards/<int:card_id>', methods=['PUT'])
@require_permission('divination:update')
@audit_log('update', 'tarot_card')
def update_tarot_card(card_id):
    """更新塔罗牌"""
    try:
        data = request.get_json()
        card = DivinationAdminService.update_tarot_card(card_id, data)
        
        if not card:
            return make_error_response('塔罗牌不存在', 404)
        
        return make_success_response(card, message='塔罗牌更新成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/tarot/cards/<int:card_id>', methods=['DELETE'])
@require_permission('divination:delete')
@audit_log('delete', 'tarot_card')
def delete_tarot_card(card_id):
    """删除塔罗牌"""
    try:
        success = DivinationAdminService.delete_tarot_card(card_id)
        
        if not success:
            return make_error_response('塔罗牌不存在', 404)
        
        return make_success_response(message='塔罗牌删除成功')
    except Exception as e:
        return make_error_response(str(e), 500)


# ==================== 八字解读管理 ====================

@divination_bp.route('/bazi/content', methods=['GET'])
@require_permission('divination:read')
def get_bazi_content():
    """获取八字解读内容列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        element_type = request.args.get('element_type')
        
        content_list, total = DivinationAdminService.get_bazi_content(
            page=page,
            page_size=page_size,
            element_type=element_type
        )
        
        return make_success_response({
            'items': content_list,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/bazi/content', methods=['POST'])
@require_permission('divination:create')
@audit_log('create', 'bazi_content')
def create_bazi_content():
    """创建八字解读内容"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['element_type', 'element_value', 'interpretation']
        for field in required_fields:
            if field not in data:
                return make_error_response(f'缺少必需字段: {field}', 400)
        
        content = DivinationAdminService.create_bazi_content(data)
        return make_success_response(content, message='八字解读创建成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/bazi/content/<int:content_id>', methods=['PUT'])
@require_permission('divination:update')
@audit_log('update', 'bazi_content')
def update_bazi_content(content_id):
    """更新八字解读内容"""
    try:
        data = request.get_json()
        content = DivinationAdminService.update_bazi_content(content_id, data)
        
        if not content:
            return make_error_response('八字解读不存在', 404)
        
        return make_success_response(content, message='八字解读更新成功')
    except ValueError as e:
        return make_error_response(str(e), 400)
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/bazi/content/<int:content_id>', methods=['DELETE'])
@require_permission('divination:delete')
@audit_log('delete', 'bazi_content')
def delete_bazi_content(content_id):
    """删除八字解读内容"""
    try:
        success = DivinationAdminService.delete_bazi_content(content_id)
        
        if not success:
            return make_error_response('八字解读不存在', 404)
        
        return make_success_response(message='八字解读删除成功')
    except Exception as e:
        return make_error_response(str(e), 500)


# ==================== 占卜订单查询 ====================

@divination_bp.route('/orders', methods=['GET'])
@require_permission('divination:read')
def get_divination_orders():
    """查询占卜订单"""
    try:
        # 获取查询参数
        divination_type = request.args.get('divination_type')  # MBTI, Tarot, Bazi
        user_id = request.args.get('user_id', type=int)
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        # 根据占卜类型查询不同的订单
        if divination_type == 'MBTI':
            orders, total = DivinationAdminService.query_mbti_orders(
                user_id=user_id,
                start_time=start_time,
                end_time=end_time,
                page=page,
                page_size=page_size
            )
        elif divination_type == 'Tarot':
            orders, total = DivinationAdminService.query_tarot_orders(
                user_id=user_id,
                start_time=start_time,
                end_time=end_time,
                page=page,
                page_size=page_size
            )
        elif divination_type == 'Bazi':
            orders, total = DivinationAdminService.query_bazi_orders(
                user_id=user_id,
                start_time=start_time,
                end_time=end_time,
                page=page,
                page_size=page_size
            )
        else:
            # 查询所有类型
            orders, total = DivinationAdminService.query_all_orders(
                user_id=user_id,
                start_time=start_time,
                end_time=end_time,
                page=page,
                page_size=page_size
            )
        
        return make_success_response({
            'items': orders,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return make_error_response(str(e), 500)


@divination_bp.route('/orders/export', methods=['GET'])
@require_permission('divination:read')
@audit_log('export', 'divination_orders')
def export_divination_orders():
    """导出占卜订单为CSV"""
    try:
        # 获取查询参数
        filters = {
            'divination_type': request.args.get('divination_type'),
            'user_id': request.args.get('user_id', type=int),
            'start_time': request.args.get('start_time'),
            'end_time': request.args.get('end_time')
        }
        
        # 移除None值
        filters = {k: v for k, v in filters.items() if v is not None}
        
        # 导出CSV
        csv_content = DivinationAdminService.export_orders_csv(filters)
        
        # 创建响应
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = 'attachment; filename=divination_orders.csv'
        
        return response
    except Exception as e:
        return make_error_response(str(e), 500)
