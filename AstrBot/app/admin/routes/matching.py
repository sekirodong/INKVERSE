"""
Matching Management API Routes

Provides REST API endpoints for social matching profile review
and algorithm configuration management.

Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6
"""

from flask import Blueprint, request, jsonify
from app.admin.services.matching_admin_service import MatchingAdminService
from app.admin.utils.decorators import require_permission, audit_log
from app.admin.utils.response import make_success_response, make_error_response
from flask_jwt_extended import jwt_required, get_jwt_identity
import logging

logger = logging.getLogger(__name__)

matching_bp = Blueprint('matching', __name__, url_prefix='/api/admin/matching')


@matching_bp.route('/profiles/pending', methods=['GET'])
@jwt_required()
@require_permission('matching:view')
def get_pending_profiles():
    """
    Get pending user profiles for review.
    
    Query Parameters:
        page: Page number (default: 1)
        page_size: Items per page (default: 20)
    
    Returns:
        JSON response with profile list and pagination info
    """
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        profiles, total = MatchingAdminService.get_pending_profiles(page, page_size)
        
        return make_success_response({
            'profiles': profiles,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'pages': (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting pending profiles: {e}", exc_info=True)
        return make_error_response(f"获取待审核资料失败: {str(e)}", status_code=500)


@matching_bp.route('/profiles/<int:profile_id>/approve', methods=['POST'])
@jwt_required()
@require_permission('matching:approve')
@audit_log(operation='approve', resource_type='matching_profile')
def approve_profile(profile_id):
    """
    Approve a user profile.
    
    Args:
        profile_id: Profile ID to approve
    
    Returns:
        JSON response with success status
    """
    try:
        admin_id = int(get_jwt_identity())
        
        success, error = MatchingAdminService.approve_profile(profile_id, admin_id)
        
        if success:
            return make_success_response({
                'profile_id': profile_id,
                'status': 'approved'
            })
        else:
            return make_error_response(error, status_code=400)
            
    except Exception as e:
        logger.error(f"Error approving profile {profile_id}: {e}", exc_info=True)
        return make_error_response(f"批准资料失败: {str(e)}", status_code=500)


@matching_bp.route('/profiles/<int:profile_id>/reject', methods=['POST'])
@jwt_required()
@require_permission('matching:reject')
@audit_log(operation='reject', resource_type='matching_profile')
def reject_profile(profile_id):
    """
    Reject a user profile.
    
    Args:
        profile_id: Profile ID to reject
    
    Request Body:
        reason: Rejection reason (required)
    
    Returns:
        JSON response with success status
    """
    try:
        data = request.get_json()
        reason = data.get('reason', '').strip()
        
        if not reason:
            return make_error_response("必须提供拒绝原因", status_code=400)
        
        admin_id = int(get_jwt_identity())
        
        success, error = MatchingAdminService.reject_profile(profile_id, admin_id, reason)
        
        if success:
            return make_success_response({
                'profile_id': profile_id,
                'status': 'rejected',
                'reason': reason
            })
        else:
            return make_error_response(error, status_code=400)
            
    except Exception as e:
        logger.error(f"Error rejecting profile {profile_id}: {e}", exc_info=True)
        return make_error_response(f"拒绝资料失败: {str(e)}", status_code=500)


@matching_bp.route('/config', methods=['GET'])
@jwt_required()
@require_permission('matching:config:view')
def get_matching_config():
    """
    Get matching algorithm configuration.
    
    Returns:
        JSON response with configuration
    """
    try:
        config = MatchingAdminService.get_matching_config()
        return make_success_response(config)
        
    except Exception as e:
        logger.error(f"Error getting matching config: {e}", exc_info=True)
        return make_error_response(f"获取匹配配置失败: {str(e)}", status_code=500)


@matching_bp.route('/config', methods=['PUT'])
@jwt_required()
@require_permission('matching:config:update')
@audit_log(operation='update', resource_type='matching_config')
def update_matching_config():
    """
    Update matching algorithm configuration.
    
    Request Body:
        mbti_weight: MBTI compatibility weight (0-100)
        distance_weight: Geographic distance weight (0-100)
        age_weight: Age range weight (0-100)
        interests_weight: Interests matching weight (0-100)
        max_distance_km: Maximum distance in kilometers (optional)
        age_range: Age range in years (optional)
    
    Returns:
        JSON response with updated configuration
    """
    try:
        data = request.get_json()
        
        if not data:
            return make_error_response("请提供配置数据", status_code=400)
        
        success, error = MatchingAdminService.update_matching_config(data)
        
        if success:
            return make_success_response({
                'message': '匹配配置更新成功',
                'config': data
            })
        else:
            return make_error_response(error, status_code=400)
            
    except Exception as e:
        logger.error(f"Error updating matching config: {e}", exc_info=True)
        return make_error_response(f"更新匹配配置失败: {str(e)}", status_code=500)
