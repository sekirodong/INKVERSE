"""桃花谭匹配路由"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
import logging

logger = logging.getLogger(__name__)

matching_routes_bp = Blueprint(
    'matching_routes', __name__, url_prefix='/api/matching'
)


@matching_routes_bp.route('/weekly', methods=['GET'])
@require_auth
def get_weekly_matches(user):
    """获取本周精选匹配推荐（最多5个）"""
    from app.services.matching_service import get_weekly_matches
    from app.models.peach_blossom import PeachBlossomProfile

    profile = PeachBlossomProfile.query.filter_by(user_id=user.id).first()
    if not profile or not profile.is_complete:
        return make_error_response(
            '请先完成桃花谭问卷才能查看匹配推荐',
            error_code='INCOMPLETE_PROFILE',
            status_code=400,
        )

    try:
        limit = min(int(request.args.get('limit', 5)), 10)
        matches = get_weekly_matches(user, limit=limit)

        results = []
        for m in matches:
            results.append({
                'user_id':  m['user_id'],
                'username': m['username'],
                'score':    m['score'],
            })

        return make_success_response({'matches': results, 'count': len(results)})
    except Exception as e:
        logger.error(f'获取本周匹配失败: {e}', exc_info=True)
        return make_error_response('获取匹配失败', error_code='INTERNAL_ERROR', status_code=500)


@matching_routes_bp.route('/score/<int:other_user_id>', methods=['GET'])
@require_auth
def get_pair_score(user, other_user_id: int):
    """获取当前用户与指定用户的详细匹配分数"""
    from app.services.matching_service import compute_match
    from app.models.peach_blossom import PeachBlossomProfile
    from app.models.user import User

    if other_user_id == user.id:
        return make_error_response('不能与自己匹配', error_code='INVALID_PARAMETER')

    my_p = PeachBlossomProfile.query.filter_by(user_id=user.id, is_complete=True).first()
    other_p = PeachBlossomProfile.query.filter_by(user_id=other_user_id, is_complete=True).first()

    if not my_p or not other_p:
        return make_error_response('双方都需要完成问卷', error_code='INCOMPLETE_PROFILE')

    other_user = User.query.get(other_user_id)
    if not other_user:
        return make_error_response('用户不存在', error_code='NOT_FOUND', status_code=404)

    try:
        result = compute_match(user, other_user, my_p, other_p)
        if result is None:
            return make_success_response({
                'matched': False,
                'reason': '因硬性条件不符，无法匹配',
            })
        return make_success_response({'matched': True, 'score': result})
    except Exception as e:
        logger.error(f'计算匹配分失败: {e}', exc_info=True)
        return make_error_response('计算失败', error_code='INTERNAL_ERROR', status_code=500)


@matching_routes_bp.route('/action', methods=['POST'])
@require_auth
def record_action(user):
    """
    记录对某个推荐用户的喜欢/跳过操作。
    Body: { "target_user_id": int, "action": "like"|"pass" }
    """
    from app.models.match import Match
    from app.models.peer_chat import PeerConversation
    from app.services.matching_service import compute_match
    from app.models.peach_blossom import PeachBlossomProfile
    from app.models.user import User
    from app.extensions import db

    data = request.get_json() or {}
    target_id = data.get('target_user_id')
    action = data.get('action')

    if not target_id or action not in ('like', 'pass'):
        return make_error_response('参数错误', error_code='INVALID_PARAMETER')

    target = User.query.get(target_id)
    if not target:
        return make_error_response('用户不存在', error_code='NOT_FOUND', status_code=404)

    my_p  = PeachBlossomProfile.query.filter_by(user_id=user.id, is_complete=True).first()
    tgt_p = PeachBlossomProfile.query.filter_by(user_id=target_id, is_complete=True).first()
    if not my_p or not tgt_p:
        return make_error_response('双方都需完成问卷', error_code='INCOMPLETE_PROFILE')

    try:
        match_rec = Match.get_or_create_for_week(user.id, target_id)

        # 如果还没计算过分数，先算一次
        if not match_rec.total_score:
            result = compute_match(user, target, my_p, tgt_p)
            if result:
                match_rec.total_score   = result['total']
                match_rec.profile_score = result['profile_score']
                match_rec.campus_score  = result['campus_score']
                match_rec.meta_score    = result['meta_score']
                match_rec.score_detail  = result['detail']

        match_rec.set_action(user.id, action)

        # 如果互相喜欢，自动创建聊天会话
        chat_created = False
        if match_rec.is_mutual:
            conv = PeerConversation.get_or_create(user.id, target_id, match_rec.id)
            db.session.flush()
            chat_created = True

        db.session.commit()

        return make_success_response({
            'action': action,
            'is_mutual': match_rec.is_mutual,
            'chat_created': chat_created,
            'match_id': match_rec.id,
        })
    except Exception as e:
        from app.extensions import db as _db
        _db.session.rollback()
        logger.error(f'记录匹配操作失败: {e}', exc_info=True)
        return make_error_response('操作失败', error_code='INTERNAL_ERROR', status_code=500)
