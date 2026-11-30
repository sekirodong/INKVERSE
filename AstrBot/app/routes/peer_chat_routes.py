"""桃花谭用户间端对端聊天路由"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
import logging

logger = logging.getLogger(__name__)

peer_chat_bp = Blueprint('peer_chat', __name__, url_prefix='/api/chat')


# ── 会话列表 ──────────────────────────────────────────────────────
@peer_chat_bp.route('/conversations', methods=['GET'])
@require_auth
def list_conversations(user):
    """获取当前用户的所有聊天会话列表（按最新消息排序）"""
    from app.models.peer_chat import PeerConversation
    from app.models.user import User

    convs = PeerConversation.query.filter(
        (PeerConversation.user_a_id == user.id) |
        (PeerConversation.user_b_id == user.id)
    ).order_by(PeerConversation.updated_at.desc()).all()

    result = []
    for conv in convs:
        other_id = conv.other_user_id(user.id)
        other    = User.query.get(other_id)
        d = conv.to_dict(viewer_id=user.id, include_last_msg=True)
        d['other_user'] = {
            'id': other.id,
            'username': other.username,
            'uid': other.uid,
        } if other else None
        result.append(d)

    return make_success_response({'conversations': result})


# ── 获取/创建单个会话 ─────────────────────────────────────────────
@peer_chat_bp.route('/conversations/<int:other_user_id>', methods=['GET'])
@require_auth
def get_or_create_conversation(user, other_user_id: int):
    """获取或创建与指定用户的聊天会话"""
    from app.models.peer_chat import PeerConversation
    from app.models.user import User
    from app.extensions import db

    if other_user_id == user.id:
        return make_error_response('不能与自己聊天', error_code='INVALID_PARAMETER')

    other = User.query.get(other_user_id)
    if not other or not other.is_active:
        return make_error_response('用户不存在', error_code='NOT_FOUND', status_code=404)

    try:
        conv = PeerConversation.get_or_create(user.id, other_user_id)
        db.session.commit()
        d = conv.to_dict(viewer_id=user.id)
        d['other_user'] = {'id': other.id, 'username': other.username, 'uid': other.uid}
        return make_success_response({'conversation': d})
    except Exception as e:
        db.session.rollback()
        logger.error(f'获取/创建会话失败: {e}', exc_info=True)
        return make_error_response('操作失败', error_code='INTERNAL_ERROR', status_code=500)


# ── 发送消息 ──────────────────────────────────────────────────────
@peer_chat_bp.route('/conversations/<int:conv_id>/messages', methods=['POST'])
@require_auth
def send_message(user, conv_id: int):
    """
    向会话发送一条消息。
    Body: { "content": str, "msg_type": "text"|"emoji"|"image" }
    """
    from app.models.peer_chat import PeerConversation, PeerMessage
    from app.extensions import db

    conv = PeerConversation.query.get(conv_id)
    if not conv:
        return make_error_response('会话不存在', error_code='NOT_FOUND', status_code=404)
    if conv.user_a_id != user.id and conv.user_b_id != user.id:
        return make_error_response('无权访问此会话', error_code='FORBIDDEN', status_code=403)

    data = request.get_json() or {}
    content  = (data.get('content') or '').strip()
    msg_type = data.get('msg_type', 'text')

    if not content:
        return make_error_response('消息内容不能为空', error_code='INVALID_PARAMETER')
    if len(content) > 1000:
        return make_error_response('消息过长（最多1000字）', error_code='INVALID_PARAMETER')
    if msg_type not in ('text', 'emoji', 'image', 'system'):
        msg_type = 'text'

    try:
        msg = PeerMessage(
            conversation_id=conv.id,
            sender_id=user.id,
            content=content,
            msg_type=msg_type,
        )
        db.session.add(msg)
        conv.message_count += 1
        conv.increment_unread(user.id)
        # 更新会话的 updated_at（触发 onupdate）
        from datetime import datetime
        conv.updated_at = datetime.utcnow()

        db.session.commit()
        return make_success_response({'message': msg.to_dict()}, status_code=201)
    except Exception as e:
        db.session.rollback()
        logger.error(f'发送消息失败: {e}', exc_info=True)
        return make_error_response('发送失败', error_code='INTERNAL_ERROR', status_code=500)


# ── 获取消息列表 ──────────────────────────────────────────────────
@peer_chat_bp.route('/conversations/<int:conv_id>/messages', methods=['GET'])
@require_auth
def get_messages(user, conv_id: int):
    """
    获取会话消息列表（分页，按时间升序）。
    Query: ?page=1&per_page=30&before_id=<message_id>
    """
    from app.models.peer_chat import PeerConversation, PeerMessage
    from app.extensions import db

    conv = PeerConversation.query.get(conv_id)
    if not conv:
        return make_error_response('会话不存在', error_code='NOT_FOUND', status_code=404)
    if conv.user_a_id != user.id and conv.user_b_id != user.id:
        return make_error_response('无权访问', error_code='FORBIDDEN', status_code=403)

    per_page = min(int(request.args.get('per_page', 30)), 100)
    before_id = request.args.get('before_id', type=int)

    q = PeerMessage.query.filter_by(conversation_id=conv_id)
    if before_id:
        q = q.filter(PeerMessage.id < before_id)
    msgs = list(reversed(q.order_by(PeerMessage.created_at.desc()).limit(per_page).all()))

    # 标记消息为已读
    try:
        conv.mark_read(user.id)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return make_success_response({
        'messages': [m.to_dict() for m in msgs],
        'has_more': len(msgs) == per_page,
    })


# ── 标记已读 ──────────────────────────────────────────────────────
@peer_chat_bp.route('/conversations/<int:conv_id>/read', methods=['POST'])
@require_auth
def mark_read(user, conv_id: int):
    """将会话中所有消息标记为已读"""
    from app.models.peer_chat import PeerConversation
    from app.extensions import db

    conv = PeerConversation.query.get(conv_id)
    if not conv:
        return make_error_response('会话不存在', error_code='NOT_FOUND', status_code=404)
    if conv.user_a_id != user.id and conv.user_b_id != user.id:
        return make_error_response('无权访问', error_code='FORBIDDEN', status_code=403)

    try:
        conv.mark_read(user.id)
        db.session.commit()
        return make_success_response({'ok': True})
    except Exception as e:
        db.session.rollback()
        return make_error_response('操作失败', error_code='INTERNAL_ERROR', status_code=500)
