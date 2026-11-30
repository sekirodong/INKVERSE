"""
Matching Admin Service

Provides management functionality for social matching system including
profile review and matching algorithm configuration.

Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7
"""

from typing import Tuple, Optional, List, Dict
from datetime import datetime
from app.extensions import db, redis_client
from app.models.peach_blossom import PeachBlossomProfile
from app.models.user import User
import json
import logging

logger = logging.getLogger(__name__)


class MatchingAdminService:
    """Social matching management service."""
    
    CACHE_KEY_CONFIG = "matching:config"
    CACHE_TTL_CONFIG = 86400  # 24 hours
    
    @staticmethod
    def get_pending_profiles(page: int = 1, page_size: int = 20) -> Tuple[List[Dict], int]:
        """
        Get pending user profiles for review.
        
        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            
        Returns:
            Tuple of (profile_list, total_count)
        """
        try:
            # Query profiles that are complete but not yet reviewed
            # For now, we'll consider all complete profiles as pending
            # In a real system, you'd have a review_status field
            query = db.session.query(PeachBlossomProfile, User).join(
                User, PeachBlossomProfile.user_id == User.id
            ).filter(
                PeachBlossomProfile.is_complete == True
            ).order_by(PeachBlossomProfile.created_at.desc())
            
            total = query.count()
            
            # Apply pagination
            offset = (page - 1) * page_size
            profiles = query.offset(offset).limit(page_size).all()
            
            result = []
            for profile, user in profiles:
                result.append({
                    'id': profile.id,
                    'user_id': profile.user_id,
                    'username': user.username,
                    'location': profile.location,
                    'height': profile.height,
                    'education': profile.education,
                    'job': profile.job,
                    'bio': profile.bio,
                    'tags': profile.tags or [],
                    'created_at': profile.created_at.isoformat() if profile.created_at else None,
                    'updated_at': profile.updated_at.isoformat() if profile.updated_at else None
                })
            
            return result, total
            
        except Exception as e:
            logger.error(f"Error getting pending profiles: {e}", exc_info=True)
            return [], 0
    
    @staticmethod
    def approve_profile(profile_id: int, admin_id: int) -> Tuple[bool, Optional[str]]:
        """
        Approve a user profile.
        
        Args:
            profile_id: Profile ID to approve
            admin_id: Admin user ID performing the action
            
        Returns:
            Tuple of (success, error_message)
        """
        try:
            profile = PeachBlossomProfile.query.filter_by(id=profile_id).first()
            
            if not profile:
                return False, "资料不存在"
            
            # In a real system, you'd update a review_status field
            # For now, we'll just log the approval
            logger.info(f"Profile {profile_id} approved by admin {admin_id}")
            
            # You could add a review_status field to the model:
            # profile.review_status = 'approved'
            # profile.reviewed_by = admin_id
            # profile.reviewed_at = datetime.utcnow()
            # db.session.commit()
            
            return True, None
            
        except Exception as e:
            logger.error(f"Error approving profile {profile_id}: {e}", exc_info=True)
            db.session.rollback()
            return False, f"批准失败: {str(e)}"
    
    @staticmethod
    def reject_profile(profile_id: int, admin_id: int, reason: str) -> Tuple[bool, Optional[str]]:
        """
        Reject a user profile.
        
        Args:
            profile_id: Profile ID to reject
            admin_id: Admin user ID performing the action
            reason: Reason for rejection (required)
            
        Returns:
            Tuple of (success, error_message)
        """
        try:
            if not reason or not reason.strip():
                return False, "必须提供拒绝原因"
            
            profile = PeachBlossomProfile.query.filter_by(id=profile_id).first()
            
            if not profile:
                return False, "资料不存在"
            
            # In a real system, you'd update a review_status field
            # For now, we'll just log the rejection
            logger.info(f"Profile {profile_id} rejected by admin {admin_id}, reason: {reason}")
            
            # You could add fields to the model:
            # profile.review_status = 'rejected'
            # profile.reviewed_by = admin_id
            # profile.reviewed_at = datetime.utcnow()
            # profile.rejection_reason = reason
            # db.session.commit()
            
            return True, None
            
        except Exception as e:
            logger.error(f"Error rejecting profile {profile_id}: {e}", exc_info=True)
            db.session.rollback()
            return False, f"拒绝失败: {str(e)}"
    
    @staticmethod
    def get_matching_config() -> Dict:
        """
        Get matching algorithm configuration.
        
        Returns:
            Configuration dictionary
        """
        try:
            # Try to get from cache first
            if redis_client:
                cached = redis_client.get(MatchingAdminService.CACHE_KEY_CONFIG)
                if cached:
                    return json.loads(cached)
            
            # Default configuration
            config = {
                'mbti_weight': 30,
                'distance_weight': 25,
                'age_weight': 20,
                'interests_weight': 25,
                'max_distance_km': 50,
                'age_range': 5
            }
            
            # Cache the configuration
            if redis_client:
                redis_client.setex(
                    MatchingAdminService.CACHE_KEY_CONFIG,
                    MatchingAdminService.CACHE_TTL_CONFIG,
                    json.dumps(config)
                )
            
            return config
            
        except Exception as e:
            logger.error(f"Error getting matching config: {e}", exc_info=True)
            # Return default config on error
            return {
                'mbti_weight': 30,
                'distance_weight': 25,
                'age_weight': 20,
                'interests_weight': 25,
                'max_distance_km': 50,
                'age_range': 5
            }
    
    @staticmethod
    def update_matching_config(config: Dict) -> Tuple[bool, Optional[str]]:
        """
        Update matching algorithm configuration.
        
        Args:
            config: Configuration dictionary with weights and parameters
            
        Returns:
            Tuple of (success, error_message)
        """
        try:
            # Validate configuration
            required_keys = ['mbti_weight', 'distance_weight', 'age_weight', 'interests_weight']
            for key in required_keys:
                if key not in config:
                    return False, f"缺少必需参数: {key}"
                
                weight = config[key]
                if not isinstance(weight, (int, float)) or weight < 0 or weight > 100:
                    return False, f"参数 {key} 必须在0-100之间"
            
            # Validate total weight equals 100
            total_weight = sum(config[key] for key in required_keys)
            if abs(total_weight - 100) > 0.01:  # Allow small floating point errors
                return False, f"权重总和必须为100，当前为{total_weight}"
            
            # In a real system, you'd save to database
            # For now, we'll just update the cache
            if redis_client:
                # Clear old cache
                redis_client.delete(MatchingAdminService.CACHE_KEY_CONFIG)
                
                # Set new cache
                redis_client.setex(
                    MatchingAdminService.CACHE_KEY_CONFIG,
                    MatchingAdminService.CACHE_TTL_CONFIG,
                    json.dumps(config)
                )
            
            logger.info(f"Matching config updated: {config}")
            return True, None
            
        except Exception as e:
            logger.error(f"Error updating matching config: {e}", exc_info=True)
            return False, f"更新失败: {str(e)}"
