"""
管理后台用户管理路由
Admin User Management Routes

提供管理员用户的CRUD操作和角色分配功能
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.admin.services.rbac_service import RBACService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response, make_paginated_response

# 创建蓝图
users_bp = Blueprint('admin_users', __name__, url_prefix='/api/admin/users')


@users_bp.route('', methods=['GET'])
@jwt_required()
@require_permission('user:read')
def get_users():
    """
    获取用户列表（分页）
    
    GET /api/admin/users?page=1&page_size=20&keyword=admin&username=张三&email=@qq.com&is_active=true
    
    Query Parameters:
        page: 页码（默认1）
        page_size: 每页大小（默认20）
        keyword: 搜索关键词（可选，搜索用户名或邮箱）
        username: 用户名精细搜索（可选）
        email: 邮箱精细搜索（可选）
        is_active: 状态过滤（可选，true/false）
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    keyword = request.args.get('keyword', '', type=str)
    username_filter = request.args.get('username', '', type=str)
    email_filter = request.args.get('email', '', type=str)
    is_active_str = request.args.get('is_active', None, type=str)
    is_active_filter = None
    if is_active_str is not None:
        is_active_filter = is_active_str.lower() in ('true', '1', 'yes')
    
    users, total, error = RBACService.get_users(
        page, page_size, keyword,
        username_filter=username_filter,
        email_filter=email_filter,
        is_active_filter=is_active_filter
    )
    
    if error:
        return make_error_response(error, 'QUERY_FAILED', status_code=500)
    
    # 返回自定义格式以匹配前端期望的 { users: [...], pagination: {...} }
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    return make_success_response({
        'users': users,
        'pagination': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'pages': total_pages
        }
    })


@users_bp.route('', methods=['POST'])
@jwt_required()
@require_permission('user:create')
@audit_log('create', 'admin_user')
def create_user():
    """
    创建管理员用户
    
    POST /api/admin/users
    
    Request Body:
    {
        "username": "newadmin",
        "password": "password123",
        "email": "newadmin@example.com",
        "role_ids": [1, 2]
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    role_ids = data.get('role_ids', [])
    
    if not username or not password or not email:
        return make_error_response('用户名、密码和邮箱不能为空', 'MISSING_FIELDS', status_code=400)
    
    user, error = RBACService.create_user(username, password, email, role_ids)
    
    if error:
        return make_error_response(error, 'CREATE_FAILED', status_code=400)
    
    return make_success_response(user, '用户创建成功', status_code=201)


@users_bp.route('/<string:user_id>', methods=['GET'])
@jwt_required()
@require_permission('user:read')
def get_user(user_id):
    """
    获取用户详情
    
    GET /api/admin/users/:id
    """
    user, error = RBACService.get_user_by_id(user_id)
    
    if error:
        return make_error_response(error, 'NOT_FOUND', status_code=404)
    
    return make_success_response(user)


@users_bp.route('/<string:user_id>', methods=['PUT'])
@jwt_required()
@require_permission('user:update')
@audit_log('update', 'admin_user')
def update_user(user_id):
    """
    更新用户信息
    
    PUT /api/admin/users/:id
    
    Request Body:
    {
        "email": "newemail@example.com",
        "is_active": true
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    success, error = RBACService.update_user(user_id, **data)
    
    if error:
        return make_error_response(error, 'UPDATE_FAILED', status_code=400)
    
    return make_success_response(None, '用户更新成功')


@users_bp.route('/<string:user_id>', methods=['DELETE'])
@jwt_required()
@require_permission('user:delete')
@audit_log('delete', 'admin_user')
def delete_user(user_id):
    """
    删除用户（软删除）
    
    DELETE /api/admin/users/:id
    """
    # 不允许删除自己
    current_user_id = get_jwt_identity()
    if current_user_id == user_id:
        return make_error_response('不能删除自己的账户', 'CANNOT_DELETE_SELF', status_code=400)
    
    success, error = RBACService.delete_user(user_id)
    
    if error:
        return make_error_response(error, 'DELETE_FAILED', status_code=400)
    
    return make_success_response(None, '用户删除成功')


@users_bp.route('/<string:user_id>/roles', methods=['POST'])
@jwt_required()
@require_permission('user:assign_roles')
@audit_log('assign_roles', 'admin_user')
def assign_roles(user_id):
    """
    为用户分配角色
    
    POST /api/admin/users/:id/roles
    
    Request Body:
    {
        "role_ids": [1, 2, 3]
    }
    """
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    role_ids = data.get('role_ids', [])
    
    if not isinstance(role_ids, list):
        return make_error_response('role_ids必须是数组', 'INVALID_TYPE', status_code=400)
    
    success, error = RBACService.assign_roles(user_id, role_ids)
    
    if error:
        return make_error_response(error, 'ASSIGN_FAILED', status_code=400)
    
    return make_success_response(None, '角色分配成功')


@users_bp.route('/<string:user_id>/ink-coins', methods=['PUT'])
@jwt_required()
@require_permission('user:update')
@audit_log('update_ink_coins', 'admin_user')
def update_ink_coins(user_id):
    """
    更新用户墨币余额
    
    PUT /api/admin/users/:id/ink-coins
    
    Request Body:
    {
        "ink_coins": 100,
        "operation": "set"  // "set" 或 "add" 或 "subtract"
    }
    """
    from app.admin.models.admin_user import AdminUser
    from app.models.ink_coin import InkCoin, InkCoinTransaction
    from app.extensions import db
    
    data = request.get_json()
    
    if not data:
        return make_error_response('请求体不能为空', 'INVALID_REQUEST', status_code=400)
    
    ink_coins = data.get('ink_coins')
    operation = data.get('operation', 'set')  # 默认为设置
    
    if ink_coins is None:
        return make_error_response('墨币数量不能为空', 'MISSING_FIELDS', status_code=400)
    
    try:
        ink_coins = int(ink_coins)
    except (ValueError, TypeError):
        return make_error_response('墨币数量必须是整数', 'INVALID_TYPE', status_code=400)
    
    if operation not in ['set', 'add', 'subtract']:
        return make_error_response('操作类型必须是 set、add 或 subtract', 'INVALID_OPERATION', status_code=400)
    
    # 解析统一的用户ID格式
    # 格式: "u_{id}" 表示普通用户, "a_{id}" 表示管理员用户
    from app.models.user import User
    
    user_type = None
    actual_id = None
    
    if isinstance(user_id, str):
        if user_id.startswith('u_'):
            user_type = 'user'
            actual_id = int(user_id[2:])
        elif user_id.startswith('a_'):
            user_type = 'admin'
            actual_id = int(user_id[2:])
        else:
            # 如果不是统一格式，尝试作为整数处理
            try:
                actual_id = int(user_id)
                user_type = 'unknown'
            except ValueError:
                return make_error_response('用户ID格式无效', 'INVALID_ID', status_code=400)
    else:
        # 如果是整数，保持向后兼容
        actual_id = user_id
        user_type = 'unknown'
    
    normal_user = None
    admin_user = None
    
    if user_type == 'user':
        # 普通用户
        normal_user = User.query.filter_by(id=actual_id).first()
        if normal_user:
            admin_user = AdminUser.query.filter_by(email=normal_user.email, is_deleted=False).first()
        else:
            return make_error_response('用户不存在', 'NOT_FOUND', status_code=404)
    
    elif user_type == 'admin':
        # 管理员用户
        admin_user = AdminUser.query.filter_by(id=actual_id, is_deleted=False).first()
        if not admin_user:
            return make_error_response('用户不存在', 'NOT_FOUND', status_code=404)
        
        # 通过管理员用户查找或创建普通用户
        normal_user = User.query.filter_by(username=admin_user.username).first()
        if not normal_user:
            # 如果没有对应的普通用户,创建一个
            normal_user = User(
                uid=User.generate_uid(),  # 生成唯一的uid
                username=admin_user.username,
                email=admin_user.email,
                password_hash=admin_user.password_hash
            )
            db.session.add(normal_user)
            db.session.flush()  # 获取 user_id
    
    else:
        # 未知类型，尝试两种查找方式
        normal_user = User.query.filter_by(id=actual_id).first()
        
        if not normal_user:
            # 如果找不到普通用户，尝试查找管理员用户
            admin_user = AdminUser.query.filter_by(id=actual_id, is_deleted=False).first()
            if not admin_user:
                return make_error_response('用户不存在', 'NOT_FOUND', status_code=404)
            
            # 通过管理员用户查找或创建普通用户
            normal_user = User.query.filter_by(username=admin_user.username).first()
            if not normal_user:
                # 如果没有对应的普通用户,创建一个
                normal_user = User(
                    uid=User.generate_uid(),  # 生成唯一的uid
                    username=admin_user.username,
                    email=admin_user.email,
                    password_hash=admin_user.password_hash
                )
                db.session.add(normal_user)
                db.session.flush()  # 获取 user_id
        else:
            # 找到了普通用户，查找对应的管理员用户
            admin_user = AdminUser.query.filter_by(email=normal_user.email, is_deleted=False).first()
    
    # 查找或创建墨币账户
    ink_coin_account = InkCoin.query.filter_by(user_id=normal_user.id).first()
    
    if not ink_coin_account:
        ink_coin_account = InkCoin(user_id=normal_user.id, balance=0)
        db.session.add(ink_coin_account)
        db.session.flush()
    
    # 执行操作
    old_account_balance = ink_coin_account.balance
    
    # 处理 admin_user 可能为 None 的情况
    old_admin_balance = 0
    if admin_user:
        old_admin_balance = admin_user.ink_coins
    
    # 确定操作原因
    admin_username = get_jwt_identity()
    
    if operation == 'set':
        if ink_coins < 0:
            return make_error_response('墨币数量不能为负数', 'INVALID_VALUE', status_code=400)
        
        # 计算差值
        diff = ink_coins - old_account_balance
        
        # 更新管理员用户的墨币（如果存在）
        if admin_user:
            admin_user.ink_coins = ink_coins
        
        # 更新墨币账户
        ink_coin_account.balance = ink_coins
        
        # 创建交易记录
        if diff != 0:
            transaction = InkCoinTransaction(
                account_id=ink_coin_account.id,
                amount=diff,
                transaction_type='admin_adjust' if diff > 0 else 'admin_deduct',
                reason=f'管理员 {admin_username} 设置墨币为 {ink_coins}'
            )
            db.session.add(transaction)
            
            # 更新累计统计
            if diff > 0:
                ink_coin_account.total_earned += diff
            else:
                ink_coin_account.total_spent += abs(diff)
        
    elif operation == 'add':
        if ink_coins < 0:
            return make_error_response('增加的墨币数量不能为负数', 'INVALID_VALUE', status_code=400)
        
        # 更新管理员用户的墨币（如果存在）
        if admin_user:
            admin_user.ink_coins += ink_coins
        
        # 更新墨币账户
        ink_coin_account.balance += ink_coins
        ink_coin_account.total_earned += ink_coins
        
        # 创建交易记录
        transaction = InkCoinTransaction(
            account_id=ink_coin_account.id,
            amount=ink_coins,
            transaction_type='admin_grant',
            reason=f'管理员 {admin_username} 增加墨币 {ink_coins}'
        )
        db.session.add(transaction)
        
    elif operation == 'subtract':
        if ink_coins < 0:
            return make_error_response('减少的墨币数量不能为负数', 'INVALID_VALUE', status_code=400)
        if ink_coin_account.balance < ink_coins:
            return make_error_response('墨币余额不足', 'INSUFFICIENT_BALANCE', status_code=400)
        
        # 更新管理员用户的墨币（如果存在）
        if admin_user:
            admin_user.ink_coins -= ink_coins
        
        # 更新墨币账户
        ink_coin_account.balance -= ink_coins
        ink_coin_account.total_spent += ink_coins
        
        # 创建交易记录
        transaction = InkCoinTransaction(
            account_id=ink_coin_account.id,
            amount=-ink_coins,
            transaction_type='admin_deduct',
            reason=f'管理员 {admin_username} 减少墨币 {ink_coins}'
        )
        db.session.add(transaction)
    
    try:
        db.session.commit()
        
        # 刷新对象以确保获取数据库中的最新值
        if admin_user:
            db.session.refresh(admin_user)
        
        # 准备响应数据
        response_data = {
            'user_id': user_id,
            'old_balance': old_account_balance,
            'new_balance': ink_coin_account.balance,
            'operation': operation,
            'amount': ink_coins,
            'transaction_created': True
        }
        
        # 如果存在管理员用户，添加相关信息
        if admin_user:
            response_data['admin_user_id'] = admin_user.id
            response_data['admin_old_balance'] = old_admin_balance
            response_data['admin_new_balance'] = admin_user.ink_coins
        
        return make_success_response(response_data, '墨币更新成功')
    except Exception as e:
        db.session.rollback()
        return make_error_response(f'更新失败: {str(e)}', 'UPDATE_FAILED', status_code=500)
