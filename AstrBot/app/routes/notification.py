"""
通知中心路由
提供站内官方通知的API接口
"""
from flask import Blueprint, jsonify, request
from app.services.notification_service import NotificationService
from app.utils.decorators import require_auth
import logging

logger = logging.getLogger(__name__)

notification_bp = Blueprint('notification', __name__, url_prefix='/api/notifications')


@notification_bp.route('/unread-status', methods=['GET'])
@require_auth
def get_unread_status(user):
    """
    获取未读通知状态（毫秒级响应）
    
    采用高水位线机制：
    - 从Redis获取最新公告ID
    - 与用户的last_read_announcement_id比较
    - 返回是否有未读通知
    
    Returns:
        {
            "ok": true,
            "data": {
                "has_unread": bool,
                "latest_id": int,
                "user_read_id": int,
                "unread_count": int
            }
        }
    """
    try:
        status = NotificationService.check_unread_status(user.id)
        
        return jsonify({
            "ok": True,
            "data": status
        }), 200
        
    except Exception as e:
        logger.error(f"获取未读状态失败: {e}")
        return jsonify({
            "ok": False,
            "error": "获取未读状态失败",
            "error_code": "UNREAD_STATUS_ERROR"
        }), 500


@notification_bp.route('/list', methods=['GET'])
@require_auth
def get_notification_list(user):
    """
    获取通知列表（分页）
    
    Query Parameters:
        - page: 页码（默认1）
        - per_page: 每页数量（默认20，最大100）
    
    Returns:
        {
            "ok": true,
            "data": {
                "items": [
                    {
                        "id": int,
                        "title": str,
                        "content": str,
                        "created_at": str,
                        "is_active": bool,
                        "priority": int
                    }
                ],
                "total": int,
                "page": int,
                "per_page": int,
                "pages": int
            }
        }
    """
    try:
        # 获取分页参数
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # 限制每页最大数量
        per_page = min(per_page, 100)
        
        # 获取公告列表
        result = NotificationService.get_announcement_list(page=page, per_page=per_page)
        
        return jsonify({
            "ok": True,
            "data": result
        }), 200
        
    except Exception as e:
        logger.error(f"获取通知列表失败: {e}")
        return jsonify({
            "ok": False,
            "error": "获取通知列表失败",
            "error_code": "LIST_ERROR"
        }), 500


@notification_bp.route('/read-all', methods=['POST'])
@require_auth
def mark_all_read(user):
    """
    标记全部已读
    
    更新用户的高水位线（last_read_announcement_id）为最新公告ID
    
    Returns:
        {
            "ok": true,
            "message": "全部标记为已读"
        }
    """
    try:
        success, error = NotificationService.mark_all_read(user.id)
        
        if success:
            return jsonify({
                "ok": True,
                "message": "全部标记为已读"
            }), 200
        else:
            return jsonify({
                "ok": False,
                "error": error or "标记失败",
                "error_code": "MARK_READ_ERROR"
            }), 500
            
    except Exception as e:
        logger.error(f"标记全部已读失败: {e}")
        return jsonify({
            "ok": False,
            "error": "标记失败",
            "error_code": "MARK_READ_ERROR"
        }), 500


# ==================== 管理员接口 ====================

        return jsonify({
            "ok": False,
            "error": "获取通告状态失败",
            "error_code": "GET_UNREAD_STATUS_FAILED"
        }), 500
