"""
管理后台审计日志路由
Admin Audit Log Routes

提供审计日志查询功能
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from datetime import datetime
from app.admin.services.audit_service import AuditService
from app.admin.utils.decorators import require_permission
from app.admin.utils.response import make_paginated_response, make_error_response, make_success_response

# 创建蓝图
audit_bp = Blueprint('admin_audit', __name__, url_prefix='/api/admin/audit-logs')


@audit_bp.route('', methods=['GET'])
@jwt_required()
@require_permission('audit:read')
def get_audit_logs():
    """
    查询审计日志（支持多条件过滤和分页）
    
    GET /api/admin/audit-logs?page=1&page_size=20&user_id=1&operation=create&resource_type=user&start_time=2024-01-01&end_time=2024-12-31
    
    Query Parameters:
        page: 页码（默认1）
        page_size: 每页大小（默认20）
        user_id: 操作人ID（可选）
        operation: 操作类型（可选）
        resource_type: 资源类型（可选）
        start_time: 开始时间（可选，格式：YYYY-MM-DD）
        end_time: 结束时间（可选，格式：YYYY-MM-DD）
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    user_id = request.args.get('user_id', type=int)
    operation = request.args.get('operation', type=str)
    resource_type = request.args.get('resource_type', type=str)
    start_time_str = request.args.get('start_time', type=str)
    end_time_str = request.args.get('end_time', type=str)
    
    # 解析时间参数
    start_time = None
    end_time = None
    
    try:
        if start_time_str:
            start_time = datetime.strptime(start_time_str, '%Y-%m-%d')
        if end_time_str:
            end_time = datetime.strptime(end_time_str, '%Y-%m-%d')
    except ValueError as e:
        return make_error_response(
            f'时间格式错误: {str(e)}',
            'INVALID_DATE_FORMAT',
            status_code=400
        )
    
    # 查询日志
    try:
        logs, total = AuditService.query(
            user_id=user_id,
            operation=operation,
            resource_type=resource_type,
            start_time=start_time,
            end_time=end_time,
            page=page,
            page_size=page_size
        )
    except Exception as e:
        return make_error_response(str(e), 'QUERY_FAILED', status_code=500)
    
    # 返回前端期望的格式: { logs: [...], pagination: {...} }
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    # 将 AuditLog 对象转换为字典
    logs_data = []
    for log in logs:
        logs_data.append({
            'id': log.id,
            'user_id': log.user_id,
            'username': log.username,
            'operation': log.operation,
            'resource_type': log.resource_type,
            'resource_id': log.resource_id,
            'details': log.details,
            'ip_address': log.ip_address,
            'user_agent': log.user_agent,
            'status': log.status,
            'error_message': log.error_message,
            'created_at': log.created_at.isoformat() if log.created_at else None
        })
    
    return make_success_response({
        'logs': logs_data,
        'pagination': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': total_pages
        }
    })
