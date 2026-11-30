"""
对话管理路由
获取对话详情、继续对话等
Requirements: 8.2, 8.3, 8.4
"""
from flask import Blueprint, request
from app.services.conversation_service import ConversationService
from app.models.conversation import Conversation
from app.models.message import Message
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth, validate_json

conversation_bp = Blueprint("conversation", __name__, url_prefix="/api/conversation")


@conversation_bp.route("/create", methods=["POST"])
@require_auth
def create_conversation(user):
    """创建新的心灵探讨对话会话"""
    try:
        service = ConversationService()
        user_identifier = f"web:{user.id}"
        conversation = service.create_new_conversation(
            user_identifier=user_identifier,
            platform="web",
            user_id=user.id
        )
        return make_success_response(data={
            "conversation_id": conversation.id,
            "created_at": conversation.created_at.isoformat() if conversation.created_at else None
        })
    except Exception as e:
        return make_error_response(
            f"创建对话失败: {str(e)}",
            error_code="INTERNAL_ERROR",
            status_code=500
        )


@conversation_bp.route("/<int:conversation_id>/messages", methods=["POST"])
@require_auth
def save_message(user, conversation_id):
    """保存一条对话消息（用户或AI）"""
    # 验证对话存在且属于当前用户
    conversation = Conversation.query.get(conversation_id)
    if not conversation:
        return make_error_response("对话不存在", error_code="NOT_FOUND", status_code=404)
    if conversation.user_id != user.id:
        return make_error_response("无权访问此对话", error_code="FORBIDDEN", status_code=403)

    data = request.get_json()
    if not data:
        return make_error_response("请求体不能为空", error_code="BAD_REQUEST", status_code=400)

    role = data.get("role")
    content = data.get("content")

    if role not in ("user", "assistant"):
        return make_error_response("role 必须是 'user' 或 'assistant'", error_code="BAD_REQUEST", status_code=400)
    if not content or not content.strip():
        return make_error_response("content 不能为空", error_code="BAD_REQUEST", status_code=400)

    try:
        service = ConversationService()
        message = service.add_message(
            conversation_id=conversation_id,
            role=role,
            content=content.strip()
        )
        return make_success_response(data={
            "message_id": message.id if message else None,
            "conversation_id": conversation_id
        })
    except Exception as e:
        return make_error_response(
            f"保存消息失败: {str(e)}",
            error_code="INTERNAL_ERROR",
            status_code=500
        )


@conversation_bp.route("/<int:conversation_id>/messages", methods=["GET"])
@require_auth
def get_conversation_messages(user, conversation_id):
    """获取对话的所有消息（支持分页）"""
    # 获取对话
    conversation = Conversation.query.get(conversation_id)
    if not conversation:
        return make_error_response("对话不存在", error_code="NOT_FOUND", status_code=404)
    
    # 验证对话属于当前用户
    if conversation.user_id != user.id:
        return make_error_response("无权访问此对话", error_code="FORBIDDEN", status_code=403)
    
    # 获取分页参数（可选）
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 100, type=int)  # 默认每页100条
    
    # 限制每页最大数量
    per_page = min(per_page, 200)
    
    # 使用索引优化的查询：idx_messages_conversation_created (conversation_id, created_at)
    # 这个查询会使用复合索引，性能很好
    if per_page > 0:
        # 分页查询
        pagination = Message.query.filter_by(conversation_id=conversation_id)\
            .order_by(Message.created_at.asc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        messages = pagination.items
        has_more = pagination.has_next
        total_pages = pagination.pages
    else:
        # 不分页，获取所有消息
        messages = Message.query.filter_by(conversation_id=conversation_id)\
            .order_by(Message.created_at.asc())\
            .all()
        has_more = False
        total_pages = 1
    
    messages_data = [{
        'id': msg.id,
        'role': msg.role,
        'content': msg.content,
        'created_at': msg.created_at.isoformat() if msg.created_at else None,
        'token_count': msg.token_count
    } for msg in messages]
    
    conversation_data = {
        'id': conversation.id,
        'created_at': conversation.created_at.isoformat() if conversation.created_at else None,
        'updated_at': conversation.updated_at.isoformat() if conversation.updated_at else None,
        'is_active': conversation.is_active,
        'message_count': conversation.message_count
    }
    
    return make_success_response(data={
        "conversation": conversation_data,
        "messages": messages_data,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "has_more": has_more,
            "total_pages": total_pages
        } if per_page > 0 else None
    })


@conversation_bp.route("/list", methods=["GET"])
@require_auth
def list_conversations(user):
    """获取当前用户的所有对话列表"""
    try:
        from sqlalchemy import func
        from app.extensions import db
        
        # 使用子查询获取每个对话的最后一条消息ID
        subquery = db.session.query(
            Message.conversation_id,
            func.max(Message.id).label('last_message_id')
        ).group_by(Message.conversation_id).subquery()
        
        # 获取用户的所有对话（按更新时间倒序）
        # 使用 outerjoin 预加载最后一条消息，避免 N+1 查询
        conversations = db.session.query(Conversation)\
            .outerjoin(subquery, Conversation.id == subquery.c.conversation_id)\
            .outerjoin(Message, Message.id == subquery.c.last_message_id)\
            .filter(Conversation.user_id == user.id)\
            .order_by(Conversation.updated_at.desc())\
            .limit(50)\
            .add_columns(
                Message.id.label('msg_id'),
                Message.role.label('msg_role'),
                Message.content.label('msg_content'),
                Message.created_at.label('msg_created_at')
            )\
            .all()
        
        conversations_data = []
        for conv, msg_id, msg_role, msg_content, msg_created_at in conversations:
            conv_dict = {
                'id': conv.id,
                'created_at': conv.created_at.isoformat() if conv.created_at else None,
                'updated_at': conv.updated_at.isoformat() if conv.updated_at else None,
                'is_active': conv.is_active,
                'message_count': conv.message_count,
                'last_message': None
            }
            
            # 如果有最后一条消息，添加到结果中
            if msg_id:
                conv_dict['last_message'] = {
                    'role': msg_role,
                    'content': msg_content[:50] if msg_content else '',  # 预览前50个字符
                    'created_at': msg_created_at.isoformat() if msg_created_at else None
                }
            
            conversations_data.append(conv_dict)
        
        return make_success_response(data={"conversations": conversations_data})
        
    except Exception as e:
        return make_error_response(
            f"获取对话列表失败: {str(e)}",
            error_code="INTERNAL_ERROR",
            status_code=500
        )
