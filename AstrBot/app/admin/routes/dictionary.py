"""
管理后台字典管理路由
Admin Dictionary Management Routes

提供字典数据的CRUD操作和状态管理功能
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.admin.services.dictionary_service import DictionaryService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response

# 创建蓝图
dictionary_bp = Blueprint('admin_dictionary', __name__, url_prefix='/api/admin/dictionaries')


@dictionary_bp.route('', methods=['GET'])
@jwt_required()
@require_permission('dictionary:read')
def get_dictionaries():
    """
    获取字典列表
    
    GET /api/admin/dictionaries?type=order_status&page=1&page_size=20
    
    Query Parameters:
        type: 字典类型（可选，如果提供则按类型过滤）
        page: 页码（默认1）
        page_size: 每页大小（默认20）
    """
    dict_type = request.args.get('type', '', type=str)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    
    # 如果提供了type参数，按类型查询
    if dict_type:
        items, error = DictionaryService.get_by_type(dict_type)
        
        if error:
            return make_error_response(error, 'QUERY_FAILED', status_code=500)
        
        return make_success_response({
            'dictionaries': items,
            'pagination': {
                'page': 1,
                'page_size': len(items),
                'total': len(items)
            }
        })
    
    # 否则返回所有字典（分页）
    items, total, error = DictionaryService.get_all(page, page_size)
    
    if error:
        return make_error_response(error, 'QUERY_FAILED', status_code=500)
    
    return make_success_response({
        'dictionaries': items,
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total': total
        }
    })


@dictionary_bp.route('', methods=['POST'])
@jwt_required()
@require_permission('dictionary:create')
@audit_log('create', 'dictionary')
def create_dictionary():
    """
    创建字典项
    
    POST /api/admin/dictionaries
    
    Request Body:
    {
        "type": "order_status",
        "code": "pending",
        "label": "待处理",
        "value": "pending",
        "sort_order": 1,
        "remark": "订单待处理状态"
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    dict_type = data.get('type')
    code = data.get('code')
    label = data.get('label')
    
    if not dict_type or not code or not label:
        return make_error_response('类型、代码和标签不能为空', 'MISSING_FIELDS', status_code=400)
    
    item, error = DictionaryService.create(
        dict_type=dict_type,
        code=code,
        label=label,
        value=data.get('value'),
        sort_order=data.get('sort_order', 0),
        remark=data.get('remark')
    )
    
    if error:
        return make_error_response(error, 'CREATE_FAILED', status_code=400)
    
    return make_success_response(item, '字典项创建成功', status_code=201)


@dictionary_bp.route('/<int:dict_id>', methods=['PUT'])
@jwt_required()
@require_permission('dictionary:update')
@audit_log('update', 'dictionary')
def update_dictionary(dict_id):
    """
    更新字典项
    
    PUT /api/admin/dictionaries/:id
    
    Request Body:
    {
        "label": "新标签",
        "value": "new_value",
        "sort_order": 2
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    success, error = DictionaryService.update(dict_id, **data)
    
    if error:
        return make_error_response(error, 'UPDATE_FAILED', status_code=400)
    
    return make_success_response(None, '字典项更新成功')


@dictionary_bp.route('/<int:dict_id>', methods=['DELETE'])
@jwt_required()
@require_permission('dictionary:delete')
@audit_log('delete', 'dictionary')
def delete_dictionary(dict_id):
    """
    删除字典项（软删除）
    
    DELETE /api/admin/dictionaries/:id
    """
    success, error = DictionaryService.delete(dict_id)
    
    if error:
        return make_error_response(error, 'DELETE_FAILED', status_code=400)
    
    return make_success_response(None, '字典项删除成功')


@dictionary_bp.route('/<int:dict_id>/toggle', methods=['PUT'])
@jwt_required()
@require_permission('dictionary:update')
@audit_log('toggle', 'dictionary')
def toggle_dictionary(dict_id):
    """
    切换字典项启用状态
    
    PUT /api/admin/dictionaries/:id/toggle
    """
    success, error = DictionaryService.toggle_status(dict_id)
    
    if error:
        return make_error_response(error, 'TOGGLE_FAILED', status_code=400)
    
    return make_success_response(None, '状态切换成功')
