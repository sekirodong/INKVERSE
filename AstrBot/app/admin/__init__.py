"""
Admin module for Astryx management backend system.

This module provides comprehensive admin functionality including:
- JWT Authentication & Authorization
- RBAC Permission Management
- Dictionary Management
- Audit Logging
- Divination System Management
- Social Matching Management
"""

from flask import Blueprint

# Create admin blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# Import and register route blueprints
from app.admin.routes.auth import auth_bp
from app.admin.routes.users import users_bp
from app.admin.routes.roles import roles_bp
from app.admin.routes.permissions import permissions_bp
from app.admin.routes.dictionary import dictionary_bp
from app.admin.routes.audit import audit_bp
from app.admin.routes.divination import divination_bp
from app.admin.routes.matching import matching_bp
from app.admin.routes.announcement import announcement_bp

# Register auth routes (they have their own url_prefix)
# We need to register them directly with the app, not as sub-blueprints
# This will be done in app/__init__.py

__all__ = [
    'admin_bp', 
    'auth_bp', 
    'users_bp', 
    'roles_bp', 
    'permissions_bp', 
    'dictionary_bp', 
    'audit_bp', 
    'divination_bp', 
    'matching_bp',
    'announcement_bp'
]

