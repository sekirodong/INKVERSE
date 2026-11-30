"""
塔罗占卜历史路由
保存和查询用户的占卜记录
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.extensions import db
from app.models.tarot_history import TarotHistory

tarot_history_bp = Blueprint('tarot_history', __name__, url_prefix='/api/tarot')


@tarot_history_bp.route('/history', methods=['POST'])
@require_auth
def save_tarot_history(user):
    """保存塔罗占卜历史"""
    data = request.get_json() or {}

    mode = data.get('mode')
    if not mode:
        return make_error_response('缺少 mode 参数', error_code='MISSING_PARAMETER')

    cards = data.get('cards')
    if not cards:
        return make_error_response('缺少 cards 参数', error_code='MISSING_PARAMETER')

    record = TarotHistory(
        user_id=user.id,
        mode=mode,
        question=data.get('question', ''),
        spread_type=data.get('spread_type', ''),
        cards=cards,
        interpretation=data.get('interpretation', ''),
        verdict=data.get('verdict', ''),
    )

    db.session.add(record)
    db.session.commit()

    return make_success_response(data={'id': record.id, 'created_at': record.created_at.isoformat()})


@tarot_history_bp.route('/history', methods=['GET'])
@require_auth
def get_tarot_history(user):
    """获取用户塔罗占卜历史列表"""
    page = max(1, request.args.get('page', 1, type=int))
    per_page = max(1, min(request.args.get('per_page', 20, type=int), 100))
    mode = request.args.get('mode', None, type=str)

    query = TarotHistory.query.filter_by(user_id=user.id)
    if mode and mode != 'all':
        query = query.filter_by(mode=mode)

    pagination = query.order_by(TarotHistory.created_at.desc()) \
        .paginate(page=page, per_page=per_page, error_out=False)

    return make_success_response(data={
        'items': [item.to_dict() for item in pagination.items],
        'total': pagination.total,
        'page': pagination.page,
        'pages': pagination.pages,
    })
