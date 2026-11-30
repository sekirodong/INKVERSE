"""
管理后台角色管理路由
Admin Role Management Routes

提供角色的CRUD操作和权限分配功能
Requirements: 2.2, 2.4
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.admin.services.rbac_service import RBACService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response

# 创建蓝图
roles_bp = Blueprint('admin_roles', __name__, url_prefix='/api/admin/roles')


@roles_bp.route('', methods=['GET'])
@jwt_required()
@require_permission('role:read')
def get_roles():
    """
    获取角色列表（分页）
    
    GET /api/admin/roles?page=1&page_size=20
    """
    from app.admin.models.role import Role
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    
    # 查询角色（分页）
    query = Role.query.filter_by(is_deleted=False)
    total = query.count()
    roles = query.offset((page - 1) * page_size).limit(page_size).all()
    
    role_list = []
    for role in roles:
        permissions = [{'id': p.id, 'name': p.name, 'code': p.code} 
                      for p in role.permissions if not p.is_deleted]
        role_list.append({
            'id': role.id,
            'name': role.name,
            'description': role.description,
            'permissions': permissions,
            'created_at': role.created_at.isoformat() if role.created_at else None,
            'updated_at': role.updated_at.isoformat() if role.updated_at else None
        })
    
    # 返回分页格式以匹配前端期望的 { roles: [...], pagination: {...} }
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    return make_success_response({
        'roles': role_list,
        'pagination': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': total_pages
        }
    })


@roles_bp.route('', methods=['POST'])
@jwt_required()
@require_permission('role:create')
@audit_log('create', 'admin_role')
def create_role():
    """
    创建角色
    
    POST /api/admin/roles
    
    Request Body:
    {
        "name": "编辑",
        "description": "内容编辑角色",
        "permission_ids": [1, 2, 3]
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    name = data.get('name')
    description = data.get('description')
    permission_ids = data.get('permission_ids', [])
    
    if not name:
        return make_error_response('角色名称不能为空', 'MISSING_FIELDS', status_code=400)
    
    role, error = RBACService.create_role(name, description, permission_ids)
    
    if error:
        return make_error_response(error, 'CREATE_FAILED', status_code=400)
    
    return make_success_response({
        'id': role.id,
        'name': role.name,
        'description': role.description
    }, '角色创建成功', status_code=201)


@roles_bp.route('/<int:role_id>', methods=['GET'])
@jwt_required()
@require_permission('role:read')
def get_role(role_id):
    """
    获取角色详情
    
    GET /api/admin/roles/:id
    """
    role = RBACService.get_role(role_id)
    
    if not role:
        return make_error_response('角色不存在', 'NOT_FOUND', status_code=404)
    
    permissions = [{'id': p.id, 'name': p.name, 'code': p.code} 
                  for p in role.permissions if not p.is_deleted]
    
    return make_success_response({
        'id': role.id,
        'name': role.name,
        'description': role.description,
        'permissions': permissions,
        'created_at': role.created_at.isoformat() if role.created_at else None,
        'updated_at': role.updated_at.isoformat() if role.updated_at else None
    })


@roles_bp.route('/<int:role_id>', methods=['PUT'])
@jwt_required()
@require_permission('role:update')
@audit_log('update', 'admin_role')
def update_role(role_id):
    """
    更新角色信息
    
    PUT /api/admin/roles/:id
    
    Request Body:
    {
        "name": "高级编辑",
        "description": "高级内容编辑角色"
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    success, error = RBACService.update_role(role_id, **data)
    
    if error:
        return make_error_response(error, 'UPDATE_FAILED', status_code=400)
    
    return make_success_response(None, '角色更新成功')


@roles_bp.route('/<int:role_id>', methods=['DELETE'])
@jwt_required()
@require_permission('role:delete')
@audit_log('delete', 'admin_role')
def delete_role(role_id):
    """
    删除角色（软删除）
    
    DELETE /api/admin/roles/:id
    """
    success, error = RBACService.delete_role(role_id)
    
    if error:
        return make_error_response(error, 'DELETE_FAILED', status_code=400)
    
    return make_success_response(None, '角色删除成功')


@roles_bp.route('/<int:role_id>/permissions', methods=['POST'])
@jwt_required()
@require_permission('role:assign_permissions')
@audit_log('assign_permissions', 'admin_role')
def assign_permissions(role_id):
    """
    为角色分配权限
    
    POST /api/admin/roles/:id/permissions
    
    Request Body:
    {
        "permission_ids": [1, 2, 3, 4, 5]
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    permission_ids = data.get('permission_ids', [])
    
    if not isinstance(permission_ids, list):
        return make_error_response('permission_ids必须是数组', 'INVALID_TYPE', status_code=400)
    
    success, error = RBACService.assign_permissions(role_id, permission_ids)
    
    if error:
        return make_error_response(error, 'ASSIGN_FAILED', status_code=400)
    
    return make_success_response(None, '权限分配成功')
