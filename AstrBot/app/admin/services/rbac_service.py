"""
RBAC Service

Provides Role-Based Access Control functionality including user, role, 
and permission management.

Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 10.2, 10.4
"""

from typing import List, Optional, Tuple, Dict
from datetime import datetime
from werkzeug.security import generate_password_hash
from app.extensions import db
import app.extensions as ext
from app.admin.models.admin_user import AdminUser
from app.admin.models.role import Role
from app.admin.models.permission import Permission
import logging

logger = logging.getLogger(__name__)


class RBACService:
    """
    RBAC (Role-Based Access Control) Service.
    
    Provides methods for:
    - User management (CRUD)
    - Role management (CRUD)
    - Permission management (CRUD)
    - Role-permission assignment
    - User-role assignment
    - Permission checking and validation
    """
    
    # Cache TTL for permissions (1 hour)
    PERMISSION_CACHE_TTL = 3600
    
    @staticmethod
    def create_user(
        username: str,
        password: str,
        email: str,
        role_ids: Optional[List[int]] = None
    ) -> Tuple[Optional[AdminUser], Optional[str]]:
        """
        Create a new admin user.
        
        Args:
            username: Username (must be unique)
            password: Plain text password (will be hashed)
            email: Email address (must be unique)
            role_ids: List of role IDs to assign to the user
        
        Returns:
            Tuple of (created user, error message)
        
        Requirements: 2.1
        """
        try:
            # Check if username already exists
            existing_user = AdminUser.query.filter_by(
                username=username, is_deleted=False
            ).first()
            if existing_user:
                return None, "用户名已存在"
            
            # Check if email already exists
            existing_email = AdminUser.query.filter_by(
                email=email, is_deleted=False
            ).first()
            if existing_email:
                return None, "邮箱已存在"
            
            # Create user
            user = AdminUser(
                username=username,
                password_hash=generate_password_hash(password),
                email=email,
                is_active=True
            )
            
            # Assign roles if provided
            if role_ids:
                roles = Role.query.filter(
                    Role.id.in_(role_ids),
                    Role.is_deleted == False
                ).all()
                user.roles = roles
            
            db.session.add(user)
            db.session.commit()
            
            return user, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_user(user_id: int) -> Optional[AdminUser]:
        """
        Get user by ID.
        
        Args:
            user_id: User ID
        
        Returns:
            User object or None
        
        Requirements: 2.1
        """
        user = AdminUser.query.filter_by(
            id=user_id, is_deleted=False
        ).first()
        
        if user:
            # 确保从数据库获取最新数据
            db.session.expire(user)
        
        return user
    
    @staticmethod
    def update_user(
        user_id,
        **kwargs
    ) -> Tuple[bool, Optional[str]]:
        """
        Update user information.
        
        Args:
            user_id: User ID (支持统一格式: "u_{id}" 普通用户 或 "a_{id}" 管理员用户)
            **kwargs: Fields to update (username, email, is_active, password)
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.1
        """
        from app.models.user import User
        
        try:
            # 解析统一ID格式
            user_type = 'unknown'
            actual_id = None
            
            if isinstance(user_id, str):
                if user_id.startswith('u_'):
                    user_type = 'user'
                    actual_id = int(user_id[2:])
                elif user_id.startswith('a_'):
                    user_type = 'admin'
                    actual_id = int(user_id[2:])
                else:
                    try:
                        actual_id = int(user_id)
                        user_type = 'unknown'
                    except ValueError:
                        return False, "用户ID格式无效"
            else:
                actual_id = user_id
                user_type = 'unknown'
            
            if user_type == 'user':
                # 更新普通用户（users 表）
                normal_user = User.query.filter_by(id=actual_id).first()
                if not normal_user:
                    return False, "用户不存在"
                
                if 'email' in kwargs:
                    existing = User.query.filter(
                        User.email == kwargs['email'],
                        User.id != actual_id
                    ).first()
                    if existing:
                        return False, "邮箱已存在"
                    normal_user.email = kwargs['email']
                
                if 'is_active' in kwargs:
                    normal_user.is_active = kwargs['is_active']
                
                if 'password' in kwargs and kwargs['password']:
                    normal_user.password_hash = generate_password_hash(kwargs['password'])
                
                db.session.commit()
                return True, None
            
            elif user_type == 'admin':
                # 更新管理员用户（admin_users 表）
                admin_user = AdminUser.query.filter_by(
                    id=actual_id, is_deleted=False
                ).first()
                
                if not admin_user:
                    return False, "用户不存在"
                
                if 'username' in kwargs:
                    existing = AdminUser.query.filter(
                        AdminUser.username == kwargs['username'],
                        AdminUser.id != actual_id,
                        AdminUser.is_deleted == False
                    ).first()
                    if existing:
                        return False, "用户名已存在"
                    admin_user.username = kwargs['username']
                
                if 'email' in kwargs:
                    existing = AdminUser.query.filter(
                        AdminUser.email == kwargs['email'],
                        AdminUser.id != actual_id,
                        AdminUser.is_deleted == False
                    ).first()
                    if existing:
                        return False, "邮箱已存在"
                    admin_user.email = kwargs['email']
                
                if 'is_active' in kwargs:
                    admin_user.is_active = kwargs['is_active']
                
                if 'password' in kwargs and kwargs['password']:
                    new_hash = generate_password_hash(kwargs['password'])
                    admin_user.password_hash = new_hash
                    # 同步密码到对应的普通用户（如果存在）
                    normal_user = User.query.filter_by(email=admin_user.email).first()
                    if normal_user:
                        normal_user.password_hash = new_hash
                
                db.session.commit()
                RBACService._clear_user_permission_cache(actual_id)
                return True, None
            
            else:
                # 未知类型：同时尝试更新 admin_users 和 users 表
                admin_user = AdminUser.query.filter_by(
                    id=actual_id, is_deleted=False
                ).first()
                
                if not admin_user:
                    return False, "用户不存在"
                
                if 'username' in kwargs:
                    existing = AdminUser.query.filter(
                        AdminUser.username == kwargs['username'],
                        AdminUser.id != actual_id,
                        AdminUser.is_deleted == False
                    ).first()
                    if existing:
                        return False, "用户名已存在"
                    admin_user.username = kwargs['username']
                
                if 'email' in kwargs:
                    existing = AdminUser.query.filter(
                        AdminUser.email == kwargs['email'],
                        AdminUser.id != actual_id,
                        AdminUser.is_deleted == False
                    ).first()
                    if existing:
                        return False, "邮箱已存在"
                    admin_user.email = kwargs['email']
                
                if 'is_active' in kwargs:
                    admin_user.is_active = kwargs['is_active']
                
                if 'password' in kwargs and kwargs['password']:
                    new_hash = generate_password_hash(kwargs['password'])
                    admin_user.password_hash = new_hash
                    normal_user = User.query.filter_by(email=admin_user.email).first()
                    if normal_user:
                        normal_user.password_hash = new_hash
                
                db.session.commit()
                RBACService._clear_user_permission_cache(actual_id)
                return True, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating user {user_id}: {e}", exc_info=True)
            return False, str(e)
    
    @staticmethod
    def delete_user(user_id) -> Tuple[bool, Optional[str]]:
        """
        Soft delete a user.
        
        Args:
            user_id: User ID (支持统一格式: "u_{id}" 普通用户 或 "a_{id}" 管理员用户)
                - 普通用户 (u_): 设置 is_active=False（软停用）
                - 管理员用户 (a_): 设置 is_deleted=True（软删除）
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.1
        """
        from app.models.user import User
        
        try:
            # 解析统一ID格式
            user_type = 'unknown'
            actual_id = None
            
            if isinstance(user_id, str):
                if user_id.startswith('u_'):
                    user_type = 'user'
                    actual_id = int(user_id[2:])
                elif user_id.startswith('a_'):
                    user_type = 'admin'
                    actual_id = int(user_id[2:])
                else:
                    try:
                        actual_id = int(user_id)
                        user_type = 'unknown'
                    except ValueError:
                        return False, "用户ID格式无效"
            else:
                actual_id = user_id
                user_type = 'unknown'
            
            if user_type == 'user':
                # 普通用户：真删除
                normal_user = User.query.filter_by(id=actual_id).first()
                if not normal_user:
                    return False, "用户不存在"
                
                # 级联删除相关联的数据以避免 IntegrityError
                from app.models.ink_coin import InkCoin, InkCoinTransaction
                from app.models.conversation import Conversation
                from app.models.message import Message
                from app.models.payment import PaymentOrder, Membership
                from app.models.soul_report import SoulReport
                from app.models.peach_blossom import PeachBlossomProfile
                from app.models.mbti_result import MBTIResult
                from app.models.fortune_record import FortuneRecord
                
                # 删除对话消息
                convs = db.session.query(Conversation.id).filter_by(user_id=actual_id).subquery()
                db.session.query(Message).filter(Message.conversation_id.in_(convs)).delete(synchronize_session=False)
                db.session.query(Conversation).filter_by(user_id=actual_id).delete(synchronize_session=False)
                
                # 删除墨币及交易记录
                ink_coins = db.session.query(InkCoin.id).filter_by(user_id=actual_id).subquery()
                db.session.query(InkCoinTransaction).filter(InkCoinTransaction.account_id.in_(ink_coins)).delete(synchronize_session=False)
                db.session.query(InkCoin).filter_by(user_id=actual_id).delete(synchronize_session=False)

                # 删除支付与会员记录
                db.session.query(PaymentOrder).filter_by(user_id=actual_id).delete(synchronize_session=False)
                db.session.query(Membership).filter_by(user_id=actual_id).delete(synchronize_session=False)
                
                # 删除命理及测算结果
                db.session.query(SoulReport).filter_by(user_id=actual_id).delete(synchronize_session=False)
                db.session.query(PeachBlossomProfile).filter_by(user_id=actual_id).delete(synchronize_session=False)
                db.session.query(MBTIResult).filter_by(user_id=actual_id).delete(synchronize_session=False)
                db.session.query(FortuneRecord).filter_by(user_id=actual_id).delete(synchronize_session=False)
                
                db.session.delete(normal_user)
                db.session.commit()
                return True, None
            
            elif user_type == 'admin':
                # 管理员用户：真删除
                # admin_users 的 roles 关联有 cascade 设置，可直接删除
                admin_user = AdminUser.query.filter_by(
                    id=actual_id, is_deleted=False
                ).first()
                if not admin_user:
                    return False, "用户不存在"
                db.session.delete(admin_user)
                db.session.commit()
                RBACService._clear_user_permission_cache(actual_id)
                return True, None
            
            else:
                # 未知类型：优先尝试 admin_users 表
                admin_user = AdminUser.query.filter_by(
                    id=actual_id, is_deleted=False
                ).first()
                if admin_user:
                    db.session.delete(admin_user)
                    db.session.commit()
                    RBACService._clear_user_permission_cache(actual_id)
                    return True, None
                
                # 再尝试 users 表
                normal_user = User.query.filter_by(id=actual_id).first()
                if normal_user:
                    from app.models.ink_coin import InkCoin, InkCoinTransaction
                    from app.models.conversation import Conversation
                    from app.models.message import Message
                    from app.models.payment import PaymentOrder, Membership
                    from app.models.soul_report import SoulReport
                    from app.models.peach_blossom import PeachBlossomProfile
                    from app.models.mbti_result import MBTIResult
                    from app.models.fortune_record import FortuneRecord
                    
                    convs = db.session.query(Conversation.id).filter_by(user_id=actual_id).subquery()
                    db.session.query(Message).filter(Message.conversation_id.in_(convs)).delete(synchronize_session=False)
                    db.session.query(Conversation).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    
                    ink_coins = db.session.query(InkCoin.id).filter_by(user_id=actual_id).subquery()
                    db.session.query(InkCoinTransaction).filter(InkCoinTransaction.account_id.in_(ink_coins)).delete(synchronize_session=False)
                    db.session.query(InkCoin).filter_by(user_id=actual_id).delete(synchronize_session=False)

                    db.session.query(PaymentOrder).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    db.session.query(Membership).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    
                    db.session.query(SoulReport).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    db.session.query(PeachBlossomProfile).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    db.session.query(MBTIResult).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    db.session.query(FortuneRecord).filter_by(user_id=actual_id).delete(synchronize_session=False)
                    
                    db.session.delete(normal_user)
                    db.session.commit()
                    return True, None
                
                return False, "用户不存在"
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error deleting user {user_id}: {e}", exc_info=True)
            return False, str(e)
    
    @staticmethod
    def assign_roles(
        user_id: int,
        role_ids: List[int]
    ) -> Tuple[bool, Optional[str]]:
        """
        Assign roles to a user.
        
        Args:
            user_id: User ID
            role_ids: List of role IDs to assign
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.5
        """
        try:
            user = AdminUser.query.filter_by(
                id=user_id, is_deleted=False
            ).first()
            
            if not user:
                return False, "用户不存在"
            
            # Get roles
            roles = Role.query.filter(
                Role.id.in_(role_ids),
                Role.is_deleted == False
            ).all()
            
            if len(roles) != len(role_ids):
                return False, "部分角色不存在"
            
            # Assign roles
            user.roles = roles
            db.session.commit()
            
            # Clear permission cache for this user
            RBACService._clear_user_permission_cache(user_id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def assign_permissions(
        role_id: int,
        permission_ids: List[int]
    ) -> Tuple[bool, Optional[str]]:
        """
        Assign permissions to a role.
        
        Args:
            role_id: Role ID
            permission_ids: List of permission IDs to assign
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.4
        """
        try:
            role = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            
            if not role:
                return False, "角色不存在"
            
            # Get permissions
            permissions = Permission.query.filter(
                Permission.id.in_(permission_ids),
                Permission.is_deleted == False
            ).all()
            
            if len(permissions) != len(permission_ids):
                return False, "部分权限不存在"
            
            # Assign permissions
            role.permissions = permissions
            db.session.commit()
            
            # Clear permission cache for all users with this role
            users = AdminUser.query.join(AdminUser.roles).filter(
                Role.id == role_id
            ).all()
            for user in users:
                RBACService._clear_user_permission_cache(user.id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def get_user_permissions(user_id: int) -> List[str]:
        """
        Get all permission codes for a user.
        
        This method uses Redis caching to improve performance.
        Cache key format: user:permissions:{user_id}
        Cache TTL: 1 hour
        
        Args:
            user_id: User ID
        
        Returns:
            List of permission codes
        
        Requirements: 2.6, 10.2, 10.4
        """
        redis_client = ext.redis_client
        # Try to get from cache
        if redis_client:
            cache_key = f"user:permissions:{user_id}"
            cached = redis_client.get(cache_key)
            if cached:
                import json
                return json.loads(cached)
        
        # Get from database
        user = AdminUser.query.filter_by(
            id=user_id, is_deleted=False
        ).first()
        
        if not user:
            return []
        
        # Collect all permission codes from user's roles
        permission_codes = set()
        for role in user.roles:
            if not role.is_deleted:
                for permission in role.permissions:
                    if not permission.is_deleted:
                        permission_codes.add(permission.code)
        
        permission_list = list(permission_codes)
        
        # Cache the result
        if redis_client:
            import json
            cache_key = f"user:permissions:{user_id}"
            redis_client.setex(
                cache_key,
                RBACService.PERMISSION_CACHE_TTL,
                json.dumps(permission_list)
            )
        
        return permission_list
    
    @staticmethod
    def check_permission(user_id: int, permission_code: str) -> bool:
        """
        Check if a user has a specific permission.
        
        Args:
            user_id: User ID
            permission_code: Permission code to check
        
        Returns:
            True if user has the permission, False otherwise
        
        Requirements: 2.6
        """
        permissions = RBACService.get_user_permissions(user_id)
        return permission_code in permissions
    
    @staticmethod
    def get_user_menu_tree(user_id: int) -> List[Dict]:
        """
        Get menu tree for a user based on their permissions.
        
        Args:
            user_id: User ID
        
        Returns:
            List of menu items in tree structure
        
        Requirements: 2.6
        """
        # Get user's permission codes
        permission_codes = RBACService.get_user_permissions(user_id)
        
        # Get all menu-type permissions that user has access to
        menu_permissions = Permission.query.filter(
            Permission.type == 'menu',
            Permission.code.in_(permission_codes),
            Permission.is_deleted == False
        ).order_by(Permission.sort_order).all()
        
        # Build tree structure
        menu_dict = {}
        for perm in menu_permissions:
            menu_dict[perm.id] = {
                'id': perm.id,
                'name': perm.name,
                'code': perm.code,
                'path': perm.path,
                'component': perm.component,
                'icon': perm.icon,
                'parent_id': perm.parent_id,
                'children': []
            }
        
        # Build parent-child relationships
        root_menus = []
        for menu_id, menu in menu_dict.items():
            if menu['parent_id'] is None:
                root_menus.append(menu)
            else:
                parent = menu_dict.get(menu['parent_id'])
                if parent:
                    parent['children'].append(menu)
        
        return root_menus
    
    @staticmethod
    def _clear_user_permission_cache(user_id: int) -> None:
        """
        Clear permission cache for a user.
        
        Args:
            user_id: User ID
        
        Requirements: 10.5
        """
        redis_client = ext.redis_client
        if redis_client:
            cache_key = f"user:permissions:{user_id}"
            redis_client.delete(cache_key)

    @staticmethod
    def get_users(
        page: int = 1,
        page_size: int = 20,
        keyword: str = '',
        username_filter: str = '',
        email_filter: str = '',
        is_active_filter=None
    ) -> Tuple[List[Dict], int, Optional[str]]:
        """
        Get paginated list of users with optional keyword search.
        获取所有用户（包括普通用户和未删除的管理员用户）
        
        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            keyword: Search keyword for username or email
            username_filter: 精细用户名搜索（包含匹配）
            email_filter: 精细邮箱搜索（包含匹配）
            is_active_filter: 状态过滤（True/False/None）
            
        Returns:
            Tuple of (user_list, total_count, error_message)
        """
        try:
            # 获取所有用户：包括普通用户和未删除的管理员用户
            from app.models.user import User
            from app.models.ink_coin import InkCoin
            
            # 查询普通用户
            user_query = db.session.query(User)
            
            # 查询管理员用户
            admin_user_query = db.session.query(AdminUser).filter_by(is_deleted=False)
            
            # Apply keyword filter to both queries
            if keyword:
                user_query = user_query.filter(
                    db.or_(
                        User.username.like(f'%{keyword}%'),
                        User.email.like(f'%{keyword}%')
                    )
                )
                admin_user_query = admin_user_query.filter(
                    db.or_(
                        AdminUser.username.like(f'%{keyword}%'),
                        AdminUser.email.like(f'%{keyword}%')
                    )
                )
            
            # Apply username filter
            if username_filter:
                user_query = user_query.filter(User.username.like(f'%{username_filter}%'))
                admin_user_query = admin_user_query.filter(AdminUser.username.like(f'%{username_filter}%'))
            
            # Apply email filter
            if email_filter:
                user_query = user_query.filter(User.email.like(f'%{email_filter}%'))
                admin_user_query = admin_user_query.filter(AdminUser.email.like(f'%{email_filter}%'))
            
            # Apply is_active filter (only to user-level records)
            if is_active_filter is not None:
                user_query = user_query.filter(User.is_active == is_active_filter)
                admin_user_query = admin_user_query.filter(AdminUser.is_active == is_active_filter)
            
            # 获取所有用户（合并普通用户和管理员用户）
            users = user_query.all()
            admin_users = admin_user_query.all()
            
            # 创建用户字典，按邮箱去重（优先保留普通用户）
            user_dict = {}
            
            # 首先添加普通用户
            for user in users:
                user_dict[user.email] = {
                    'type': 'user',
                    'user': user,
                    'admin_user': None
                }
            
            # 然后添加管理员用户（如果邮箱不存在于字典中）
            for admin_user in admin_users:
                if admin_user.email not in user_dict:
                    user_dict[admin_user.email] = {
                        'type': 'admin',
                        'user': None,
                        'admin_user': admin_user
                    }
                else:
                    # 如果已经存在普通用户，关联对应的管理员用户
                    user_dict[admin_user.email]['admin_user'] = admin_user
            
            # 转换为列表并排序
            all_users = list(user_dict.values())
            
            # 按创建时间排序（管理员用户使用admin_user的创建时间）
            def get_created_at(user_data):
                if user_data['type'] == 'user' and user_data['user']:
                    return user_data['user'].created_at
                elif user_data['type'] == 'admin' and user_data['admin_user']:
                    return user_data['admin_user'].created_at
                return datetime.min
            
            all_users.sort(key=get_created_at, reverse=True)
            
            # Get total count
            total = len(all_users)
            
            # Apply pagination
            offset = (page - 1) * page_size
            paginated_users = all_users[offset:offset + page_size]
            
            # Format user data
            user_list = []
            for user_data in paginated_users:
                user_type = user_data['type']
                user = user_data['user']
                admin_user = user_data['admin_user']
                
                if user_type == 'user' and user:
                    # 处理普通用户
                    # 获取墨币余额
                    ink_coins = 0
                    ink_coin_account = InkCoin.query.filter_by(user_id=user.id).first()
                    if ink_coin_account:
                        ink_coins = ink_coin_account.balance
                    
                    # 检查是否为未删除的管理员用户
                    is_admin_user = admin_user is not None
                    
                    # 同步墨币余额到 admin_users 表
                    if admin_user and admin_user.ink_coins != ink_coins:
                        admin_user.ink_coins = ink_coins
                    
                    # 生成统一的ID
                    unified_id = f"u_{user.id}"
                    if is_admin_user and admin_user:
                        unified_id = f"a_{admin_user.id}"
                    
                    formatted_user = {
                        'id': unified_id,
                        'original_id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'status': 'active' if user.is_active else 'inactive',
                        'roles': [],  # 普通用户没有角色
                        'permissions': [],  # 普通用户没有权限
                        'created_at': user.created_at.isoformat() if user.created_at else None,
                        'updated_at': user.created_at.isoformat() if user.created_at else None,
                        'ink_coins': ink_coins,
                        'is_active': user.is_active,
                        'uid': user.uid,
                        'is_admin': user.is_admin,
                        'is_admin_user': is_admin_user,
                        'last_login': user.last_login.isoformat() if user.last_login else None
                    }
                    
                elif user_type == 'admin' and admin_user:
                    # 处理管理员用户（没有对应的普通用户）
                    is_admin_user = True
                    
                    # 生成统一的ID
                    unified_id = f"a_{admin_user.id}"
                    
                    formatted_user = {
                        'id': unified_id,
                        'original_id': admin_user.id,
                        'username': admin_user.username,
                        'email': admin_user.email,
                        'status': 'active' if admin_user.is_active else 'inactive',
                        'roles': [{'id': role.id, 'name': role.name} for role in admin_user.roles if not role.is_deleted],
                        'permissions': RBACService.get_user_permissions(admin_user.id),
                        'created_at': admin_user.created_at.isoformat() if admin_user.created_at else None,
                        'updated_at': admin_user.updated_at.isoformat() if admin_user.updated_at else None,
                        'ink_coins': admin_user.ink_coins,
                        'is_active': admin_user.is_active,
                        'uid': None,  # 管理员用户没有UID
                        'is_admin': True,
                        'is_admin_user': is_admin_user,
                        'last_login': None  # 管理员用户没有last_login字段
                    }
                else:
                    # 跳过无效数据
                    continue
                
                user_list.append(formatted_user)
            
            # 提交可能的墨币同步更新
            db.session.commit()
            
            return user_list, total, None
            
        except Exception as e:
            logger.error(f"Error getting users: {e}", exc_info=True)
            return [], 0, f"查询用户列表失败: {str(e)}"
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        """
        Get user details by ID.
        通过ID获取用户详情（支持普通用户和管理员用户）
        
        Args:
            user_id: User ID (支持统一格式: "u_{id}" 或 "a_{id}")
            
        Returns:
            Tuple of (user_dict, error_message)
        """
        try:
            from app.models.user import User
            from app.models.ink_coin import InkCoin
            
            # 解析统一的用户ID格式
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
                        return None, "用户ID格式无效"
            else:
                # 如果是整数，保持向后兼容
                actual_id = user_id
                user_type = 'unknown'
            
            # 首先尝试查找普通用户
            user = None
            admin_user = None
            
            if user_type == 'user':
                user = User.query.filter_by(id=actual_id).first()
                if not user:
                    return None, "用户不存在"
            elif user_type == 'admin':
                admin_user = AdminUser.query.filter_by(id=actual_id, is_deleted=False).first()
                if not admin_user:
                    return None, "用户不存在"
            else:
                # 未知类型，尝试两种查找方式
                user = User.query.filter_by(id=actual_id).first()
                if not user:
                    admin_user = AdminUser.query.filter_by(id=actual_id, is_deleted=False).first()
            
            if not user and not admin_user:
                return None, "用户不存在"
            
            if admin_user:
                # 处理管理员用户
                # 生成统一的ID
                unified_id = f"a_{admin_user.id}"
                
                user_dict = {
                    'id': unified_id,
                    'original_id': admin_user.id,
                    'username': admin_user.username,
                    'email': admin_user.email,
                    'is_active': admin_user.is_active,
                    'is_admin': True,
                    'is_admin_user': True,
                    'ink_coins': admin_user.ink_coins,
                    'roles': [{'id': role.id, 'name': role.name} for role in admin_user.roles if not role.is_deleted],
                    'permissions': RBACService.get_user_permissions(admin_user.id),
                    'created_at': admin_user.created_at.isoformat() if admin_user.created_at else None,
                    'updated_at': admin_user.updated_at.isoformat() if admin_user.updated_at else None
                }
                
                return user_dict, None
            
            # 处理普通用户
            # 获取墨币余额
            ink_coins = 0
            ink_coin_account = InkCoin.query.filter_by(user_id=user.id).first()
            if ink_coin_account:
                ink_coins = ink_coin_account.balance
            
            # 检查是否为未删除的管理员用户
            is_admin_user = False
            admin_user = AdminUser.query.filter_by(
                email=user.email, 
                is_deleted=False  # 只检查未删除的管理员用户
            ).first()
            if admin_user:
                is_admin_user = True
                # 同步墨币余额到 admin_users 表
                if admin_user.ink_coins != ink_coins:
                    admin_user.ink_coins = ink_coins
                    db.session.commit()
            
            # 转换为前端期望的格式
            # 生成统一的ID
            unified_id = f"u_{user.id}"
            if is_admin_user and admin_user:
                unified_id = f"a_{admin_user.id}"
            
            user_dict = {
                'id': unified_id,
                'original_id': user.id,
                'username': user.username,
                'email': user.email,
                'status': 'active' if user.is_active else 'inactive',  # 前端期望的status字段
                'roles': [],  # 普通用户没有角色，返回空数组
                'permissions': [],  # 普通用户没有权限，返回空数组
                'created_at': user.created_at.isoformat() if user.created_at else None,
                'updated_at': user.created_at.isoformat() if user.created_at else None,  # User模型没有updated_at字段
                'ink_coins': ink_coins,
                'is_active': user.is_active,  # 保留原始字段
                'uid': user.uid,  # 额外字段
                'is_admin': user.is_admin,  # 额外字段
                'is_admin_user': is_admin_user,
                'last_login': user.last_login.isoformat() if user.last_login else None
            }
            
            return user_dict, None
            
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}", exc_info=True)
            return None, f"获取用户信息失败: {str(e)}"

    @staticmethod
    def create_role(
        name: str,
        description: Optional[str] = None,
        permission_ids: Optional[List[int]] = None
    ) -> Tuple[Optional[Role], Optional[str]]:
        """
        Create a new role.
        
        Args:
            name: Role name (must be unique)
            description: Role description
            permission_ids: List of permission IDs to assign to the role
        
        Returns:
            Tuple of (created role, error message)
        
        Requirements: 2.2
        """
        try:
            # Check if role name already exists
            existing_role = Role.query.filter_by(
                name=name, is_deleted=False
            ).first()
            if existing_role:
                return None, "角色名称已存在"
            
            # Create role
            role = Role(
                name=name,
                description=description
            )
            
            # Assign permissions if provided
            if permission_ids:
                permissions = Permission.query.filter(
                    Permission.id.in_(permission_ids),
                    Permission.is_deleted == False
                ).all()
                role.permissions = permissions
            
            db.session.add(role)
            db.session.commit()
            
            return role, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_role(role_id: int) -> Optional[Role]:
        """
        Get role by ID.
        
        Args:
            role_id: Role ID
        
        Returns:
            Role object or None
        
        Requirements: 2.2
        """
        return Role.query.filter_by(
            id=role_id, is_deleted=False
        ).first()
    
    @staticmethod
    def update_role(
        role_id: int,
        **kwargs
    ) -> Tuple[bool, Optional[str]]:
        """
        Update role information.
        
        Args:
            role_id: Role ID
            **kwargs: Fields to update (name, description)
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.2
        """
        try:
            role = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            
            if not role:
                return False, "角色不存在"
            
            # Update fields
            if 'name' in kwargs:
                # Check if new name is unique
                existing = Role.query.filter(
                    Role.name == kwargs['name'],
                    Role.id != role_id,
                    Role.is_deleted == False
                ).first()
                if existing:
                    return False, "角色名称已存在"
                role.name = kwargs['name']
            
            if 'description' in kwargs:
                role.description = kwargs['description']
            
            db.session.commit()
            
            # Clear permission cache for all users with this role
            users = AdminUser.query.join(AdminUser.roles).filter(
                Role.id == role_id
            ).all()
            for user in users:
                RBACService._clear_user_permission_cache(user.id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def delete_role(role_id: int) -> Tuple[bool, Optional[str]]:
        """
        Soft delete a role.
        
        Args:
            role_id: Role ID
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.2
        """
        try:
            role = Role.query.filter_by(
                id=role_id, is_deleted=False
            ).first()
            
            if not role:
                return False, "角色不存在"
            
            role.is_deleted = True
            db.session.commit()
            
            # Clear permission cache for all users with this role
            users = AdminUser.query.join(AdminUser.roles).filter(
                Role.id == role_id
            ).all()
            for user in users:
                RBACService._clear_user_permission_cache(user.id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)

    @staticmethod
    def create_permission(
        name: str,
        code: str,
        perm_type: str,
        parent_id: Optional[int] = None,
        path: Optional[str] = None,
        component: Optional[str] = None,
        icon: Optional[str] = None,
        sort_order: int = 0
    ) -> Tuple[Optional[Permission], Optional[str]]:
        """
        Create a new permission.
        
        Args:
            name: Permission name
            code: Permission code (must be unique, e.g., "user:create")
            perm_type: Permission type (menu/button/api)
            parent_id: Parent permission ID
            path: Route path (for menu type)
            component: Component path (for menu type)
            icon: Icon name (for menu type)
            sort_order: Sort order
        
        Returns:
            Tuple of (created permission, error message)
        
        Requirements: 2.3
        """
        try:
            # Check if permission code already exists
            existing_perm = Permission.query.filter_by(
                code=code, is_deleted=False
            ).first()
            if existing_perm:
                return None, "权限代码已存在"
            
            # Validate permission type
            if perm_type not in ['menu', 'button', 'api']:
                return None, "权限类型必须是 menu, button 或 api"
            
            # Create permission
            permission = Permission(
                name=name,
                code=code,
                type=perm_type,
                parent_id=parent_id,
                path=path,
                component=component,
                icon=icon,
                sort_order=sort_order
            )
            
            db.session.add(permission)
            db.session.commit()
            
            return permission, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_permission(permission_id: int) -> Optional[Permission]:
        """
        Get permission by ID.
        
        Args:
            permission_id: Permission ID
        
        Returns:
            Permission object or None
        
        Requirements: 2.3
        """
        return Permission.query.filter_by(
            id=permission_id, is_deleted=False
        ).first()
    
    @staticmethod
    def update_permission(
        permission_id: int,
        **kwargs
    ) -> Tuple[bool, Optional[str]]:
        """
        Update permission information.
        
        Args:
            permission_id: Permission ID
            **kwargs: Fields to update (name, code, type, path, component, icon, sort_order)
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.3
        """
        try:
            permission = Permission.query.filter_by(
                id=permission_id, is_deleted=False
            ).first()
            
            if not permission:
                return False, "权限不存在"
            
            # Update fields
            if 'name' in kwargs:
                permission.name = kwargs['name']
            
            if 'code' in kwargs:
                # Check if new code is unique
                existing = Permission.query.filter(
                    Permission.code == kwargs['code'],
                    Permission.id != permission_id,
                    Permission.is_deleted == False
                ).first()
                if existing:
                    return False, "权限代码已存在"
                permission.code = kwargs['code']
            
            if 'type' in kwargs:
                if kwargs['type'] not in ['menu', 'button', 'api']:
                    return False, "权限类型必须是 menu, button 或 api"
                permission.type = kwargs['type']
            
            if 'path' in kwargs:
                permission.path = kwargs['path']
            
            if 'component' in kwargs:
                permission.component = kwargs['component']
            
            if 'icon' in kwargs:
                permission.icon = kwargs['icon']
            
            if 'sort_order' in kwargs:
                permission.sort_order = kwargs['sort_order']
            
            if 'parent_id' in kwargs:
                permission.parent_id = kwargs['parent_id']
            
            db.session.commit()
            
            # Clear permission cache for all users that have roles with this permission
            roles = permission.roles.all()
            for role in roles:
                if not role.is_deleted:
                    users = AdminUser.query.join(AdminUser.roles).filter(
                        Role.id == role.id
                    ).all()
                    for user in users:
                        RBACService._clear_user_permission_cache(user.id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def delete_permission(permission_id: int) -> Tuple[bool, Optional[str]]:
        """
        Soft delete a permission.
        
        Args:
            permission_id: Permission ID
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 2.3
        """
        try:
            permission = Permission.query.filter_by(
                id=permission_id, is_deleted=False
            ).first()
            
            if not permission:
                return False, "权限不存在"
            
            permission.is_deleted = True
            db.session.commit()
            
            # Clear permission cache for all users that have roles with this permission
            roles = permission.roles.all()
            for role in roles:
                if not role.is_deleted:
                    users = AdminUser.query.join(AdminUser.roles).filter(
                        Role.id == role.id
                    ).all()
                    for user in users:
                        RBACService._clear_user_permission_cache(user.id)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
