"""
管理后台权限管理路由
Admin Permission Management Routes

提供权限的CRUD操作和权限树查询功能
Requirements: 2.3
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.admin.services.rbac_service import RBACService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response

# 创建蓝图
permissions_bp = Blueprint('admin_permissions', __name__, url_prefix='/api/admin/permissions')


@permissions_bp.route('', methods=['GET'])
@jwt_required()
@require_permission('permission:read')
def get_permissions():
    """
    获取权限列表
    
    GET /api/admin/permissions
    """
    from app.admin.models.permission import Permission
    
    permissions = Permission.query.filter_by(is_deleted=False).order_by(Permission.sort_order).all()
    
    permission_list = []
    for perm in permissions:
        permission_list.append({
            'id': perm.id,
            'name': perm.name,
            'code': perm.code,
            'type': perm.type,
            'parent_id': perm.parent_id,
            'path': perm.path,
            'component': perm.component,
            'icon': perm.icon,
            'sort_order': perm.sort_order,
            'created_at': perm.created_at.isoformat() if perm.created_at else None,
            'updated_at': perm.updated_at.isoformat() if perm.updated_at else None
        })
    
    return make_success_response(permission_list)


@permissions_bp.route('/tree', methods=['GET'])
@jwt_required()
@require_permission('permission:read')
def get_permission_tree():
    """
    获取权限树结构
    
    GET /api/admin/permissions/tree
    
    返回树形结构的权限列表，用于前端展示
    """
    from app.admin.models.permission import Permission
    
    permissions = Permission.query.filter_by(is_deleted=False).order_by(Permission.sort_order).all()
    
    # 构建权限字典
    perm_dict = {}
    for perm in permissions:
        perm_dict[perm.id] = {
            'id': perm.id,
            'name': perm.name,
            'code': perm.code,
            'type': perm.type,
            'parent_id': perm.parent_id,
            'path': perm.path,
            'component': perm.component,
            'icon': perm.icon,
            'sort_order': perm.sort_order,
            'children': []
        }
    
    # 构建树形结构
    tree = []
    for perm_id, perm_data in perm_dict.items():
        if perm_data['parent_id'] is None:
            tree.append(perm_data)
        else:
            parent = perm_dict.get(perm_data['parent_id'])
            if parent:
                parent['children'].append(perm_data)
    
    return make_success_response(tree)


@permissions_bp.route('', methods=['POST'])
@jwt_required()
@require_permission('permission:create')
@audit_log('create', 'admin_permission')
def create_permission():
    """
    创建权限
    
    POST /api/admin/permissions
    
    Request Body:
    {
        "name": "用户管理",
        "code": "user:manage",
        "type": "menu",
        "parent_id": null,
        "path": "/users",
        "component": "views/users/index.vue",
        "icon": "user",
        "sort_order": 1
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    name = data.get('name')
    code = data.get('code')
    perm_type = data.get('type')
    parent_id = data.get('parent_id')
    path = data.get('path')
    component = data.get('component')
    icon = data.get('icon')
    sort_order = data.get('sort_order', 0)
    
    if not name or not code or not perm_type:
        return make_error_response('权限名称、代码和类型不能为空', 'MISSING_FIELDS', status_code=400)
    
    permission, error = RBACService.create_permission(
        name=name,
        code=code,
        perm_type=perm_type,
        parent_id=parent_id,
        path=path,
        component=component,
        icon=icon,
        sort_order=sort_order
    )
    
    if error:
        return make_error_response(error, 'CREATE_FAILED', status_code=400)
    
    return make_success_response({
        'id': permission.id,
        'name': permission.name,
        'code': permission.code,
        'type': permission.type
    }, '权限创建成功', status_code=201)


@permissions_bp.route('/<int:permission_id>', methods=['GET'])
@jwt_required()
@require_permission('permission:read')
def get_permission(permission_id):
    """
    获取权限详情
    
    GET /api/admin/permissions/:id
    """
    permission = RBACService.get_permission(permission_id)
    
    if not permission:
        return make_error_response('权限不存在', 'NOT_FOUND', status_code=404)
    
    return make_success_response({
        'id': permission.id,
        'name': permission.name,
        'code': permission.code,
        'type': permission.type,
        'parent_id': permission.parent_id,
        'path': permission.path,
        'component': permission.component,
        'icon': permission.icon,
        'sort_order': permission.sort_order,
        'created_at': permission.created_at.isoformat() if permission.created_at else None,
        'updated_at': permission.updated_at.isoformat() if permission.updated_at else None
    })


@permissions_bp.route('/<int:permission_id>', methods=['PUT'])
@jwt_required()
@require_permission('permission:update')
@audit_log('update', 'admin_permission')
def update_permission(permission_id):
    """
    更新权限信息
    
    PUT /api/admin/permissions/:id
    
    Request Body:
    {
        "name": "用户管理（更新）",
        "sort_order": 2
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    success, error = RBACService.update_permission(permission_id, **data)
    
    if error:
        return make_error_response(error, 'UPDATE_FAILED', status_code=400)
    
    return make_success_response(None, '权限更新成功')


@permissions_bp.route('/<int:permission_id>', methods=['DELETE'])
@jwt_required()
@require_permission('permission:delete')
@audit_log('delete', 'admin_permission')
def delete_permission(permission_id):
    """
    删除权限（软删除）
    
    DELETE /api/admin/permissions/:id
    """
    success, error = RBACService.delete_permission(permission_id)
    
    if error:
        return make_error_response(error, 'DELETE_FAILED', status_code=400)
    
    return make_success_response(None, '权限删除成功')
