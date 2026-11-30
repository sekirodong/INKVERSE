from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.services.notification_service import NotificationService
from app.admin.utils.decorators import audit_log
import logging

logger = logging.getLogger(__name__)

announcement_bp = Blueprint('admin_announcement', __name__, url_prefix='/api/admin/announcements')

@announcement_bp.route('/list', methods=['GET'])
@jwt_required()
def get_admin_notification_list():
    """
    获取全部通告列表（管理员专用）
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    per_page = min(per_page, 100)
    
    result = NotificationService.get_admin_announcement_list(page=page, per_page=per_page)
    return jsonify({"ok": True, "data": result}), 200

@announcement_bp.route('/create', methods=['POST'])
@jwt_required()
@audit_log('create', 'announcement')
def create_announcement():
    """管理员发布新公告"""
    data = request.json
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({"ok": False, "error": "数据不完整"}), 400
        
    NotificationService.create_announcement(
        title=data['title'],
        content=data['content'],
        priority=data.get('priority', 0)
    )
    return jsonify({"ok": True}), 200

@announcement_bp.route('/<int:announcement_id>', methods=['DELETE'])
@jwt_required()
@audit_log('delete', 'announcement')
def delete_announcement(announcement_id):
    success = NotificationService.delete_announcement(announcement_id)
    if success:
        return jsonify({"ok": True}), 200
    return jsonify({"ok": False, "error": "删除失败，记录不存在"}), 400

@announcement_bp.route('/<int:announcement_id>/status', methods=['PUT'])
@jwt_required()
@audit_log('update', 'announcement')
def update_announcement_status(announcement_id):
    data = request.json
    is_active = data.get('is_active') if data else None
    
    if is_active is None:
        return jsonify({"ok": False, "error": "缺少 is_active 参数"}), 400
        
    success = NotificationService.update_announcement_status(announcement_id, is_active)
    if success:
        return jsonify({"ok": True}), 200
    return jsonify({"ok": False, "error": "更新失败，记录不存在"}), 400
