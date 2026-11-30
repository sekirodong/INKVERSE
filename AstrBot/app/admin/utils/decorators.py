"""
Decorators for Admin System

Provides decorators for permission checking and audit logging.
Requirements: 2.6, 4.3
"""

from functools import wraps
from typing import Callable, Optional
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request, get_jwt
from app.admin.services.audit_service import AuditService


def audit_log(operation: str, resource_type: str):
    """
    Decorator to automatically log operations to audit log.
    
    This decorator:
    - Captures function execution results and exceptions
    - Extracts IP address and User-Agent from Flask request
    - Extracts user information from JWT token
    - Logs the operation to the audit log
    
    Args:
        operation: Operation type (create/update/delete/read)
        resource_type: Type of resource being operated on
    
    Usage:
        @audit_log("create", "user")
        def create_user():
            pass
    
    Requirements: 4.3
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Extract user information from JWT
            user_id = None
            username = None
            try:
                verify_jwt_in_request()
                
                # Get user_id from JWT identity (sub claim)
                user_id_str = get_jwt_identity()
                user_id = int(user_id_str)
                
                # Get username from JWT claims
                jwt_claims = get_jwt()
                username = jwt_claims.get('username', f"user_{user_id}")
            except Exception:
                # If JWT verification fails, we still want to execute the function
                # but we won't log the audit entry
                pass
            
            # Execute the function
            status = "success"
            error_message = None
            resource_id = None
            details = None
            
            try:
                result = f(*args, **kwargs)
                
                # Try to extract resource_id from result if it's a dict or object
                if isinstance(result, dict):
                    resource_id = result.get('id')
                    details = {'result': result}
                elif hasattr(result, 'id'):
                    resource_id = str(result.id)
                    details = {'result': 'object_created'}
                
                # Log the successful operation
                if user_id and username:
                    AuditService.log(
                        user_id=user_id,
                        username=username,
                        operation=operation,
                        resource_type=resource_type,
                        resource_id=str(resource_id) if resource_id else None,
                        details=details,
                        status=status,
                        error_message=error_message,
                        request=request
                    )
                
                return result
                
            except Exception as e:
                # Log the failed operation
                status = "failure"
                error_message = str(e)
                
                if user_id and username:
                    AuditService.log(
                        user_id=user_id,
                        username=username,
                        operation=operation,
                        resource_type=resource_type,
                        resource_id=None,
                        details={'error': error_message},
                        status=status,
                        error_message=error_message,
                        request=request
                    )
                
                # Re-raise the exception
                raise
        
        return decorated_function
    return decorator


def require_permission(permission_code: str):
    """
    Decorator to check if user has required permission.
    
    This decorator:
    - Extracts user_id from JWT token
    - Checks if user has the required permission
    - Returns 403 error if permission is denied
    - Automatically logs the permission check to audit log
    
    Args:
        permission_code: Permission code to check (e.g., "user:create")
    
    Usage:
        @require_permission("user:create")
        def create_user():
            pass
    
    Requirements: 2.6
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Verify JWT token
            try:
                verify_jwt_in_request()
                
                # Get user_id from JWT identity (sub claim)
                user_id_str = get_jwt_identity()
                user_id = int(user_id_str)
                
                # Get username from JWT claims
                jwt_claims = get_jwt()
                username = jwt_claims.get('username', f"user_{user_id}")
                
                # Check permission
                from app.admin.services.rbac_service import RBACService
                has_permission = RBACService.check_permission(user_id, permission_code)
                
                if not has_permission:
                    # Log the failed permission check
                    AuditService.log(
                        user_id=user_id,
                        username=username,
                        operation="access",
                        resource_type="permission",
                        resource_id=permission_code,
                        details={'permission_code': permission_code},
                        status="failure",
                        error_message="Permission denied",
                        request=request
                    )
                    
                    return jsonify({
                        'ok': False,
                        'error': 'Permission denied',
                        'error_code': 'PERMISSION_DENIED'
                    }), 403
                
                # Permission granted, execute function
                return f(*args, **kwargs)
                
            except Exception as e:
                return jsonify({
                    'ok': False,
                    'error': str(e),
                    'error_code': 'AUTH_ERROR'
                }), 401
        
        return decorated_function
    return decorator
