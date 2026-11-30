"""
JWT Utility Functions

Provides JWT token generation, verification, and blacklist management.
Requirements: 1.1, 1.2, 1.3, 1.5
"""

import os
import uuid
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_jwt,
    get_jwt_identity
)
import app.extensions as ext
import logging

logger = logging.getLogger(__name__)


class JWTUtils:
    """JWT token management utilities"""
    
    # Token expiration times (in seconds)
    ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', '900'))  # 15 minutes
    REFRESH_TOKEN_EXPIRES = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', '604800'))  # 7 days
    
    # Redis key prefixes
    BLACKLIST_PREFIX = 'jwt:blacklist:'
    TOKEN_ID_PREFIX = 'jwt:token_id:'
    
    @staticmethod
    def generate_tokens(user_id, username: str, roles: list = None, 
                       permissions: list = None) -> Tuple[str, str]:
        """
        Generate access token and refresh token for a user.
        
        Requirements: 1.1
        
        Args:
            user_id: User ID (int or str, will be converted to str for JWT)
            username: Username
            roles: List of role names (optional)
            permissions: List of permission codes (optional)
            
        Returns:
            Tuple of (access_token, refresh_token)
        """
        # Ensure user_id is a string for JWT
        user_id_str = str(user_id)
        
        # Generate unique token ID for refresh token
        token_id = str(uuid.uuid4())
        
        # Additional claims for access token
        access_additional_claims = {
            'username': username,
            'roles': roles or [],
            'permissions': permissions or [],
            'type': 'access'
        }
        
        # Additional claims for refresh token
        refresh_additional_claims = {
            'token_id': token_id,
            'type': 'refresh'
        }
        
        # Create tokens with string identity
        access_token = create_access_token(
            identity=user_id_str,
            additional_claims=access_additional_claims,
            expires_delta=timedelta(seconds=JWTUtils.ACCESS_TOKEN_EXPIRES)
        )
        
        refresh_token = create_refresh_token(
            identity=user_id_str,
            additional_claims=refresh_additional_claims,
            expires_delta=timedelta(seconds=JWTUtils.REFRESH_TOKEN_EXPIRES)
        )
        
        # Store token_id in Redis for tracking
        redis_client = ext.redis_client
        if redis_client:
            try:
                redis_key = f"{JWTUtils.TOKEN_ID_PREFIX}{token_id}"
                redis_client.setex(
                    redis_key,
                    JWTUtils.REFRESH_TOKEN_EXPIRES,
                    user_id_str
                )
            except Exception as e:
                logger.warning(f"Failed to store token_id in Redis: {e}")
        
        return access_token, refresh_token
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict]:
        """
        Verify a JWT token and return its payload.
        
        Requirements: 1.2
        
        Args:
            token: JWT token string
            
        Returns:
            Token payload dictionary if valid, None otherwise
        """
        try:
            # Decode the token
            payload = decode_token(token)
            
            # Check if token is blacklisted
            jti = payload.get('jti')
            if jti and JWTUtils.is_token_blacklisted(jti):
                logger.warning(f"Token {jti} is blacklisted")
                return None
            
            return payload
        except Exception as e:
            logger.warning(f"Token verification failed: {e}")
            return None
    
    @staticmethod
    def add_token_to_blacklist(jti: str, expires_in: int) -> None:
        """
        Add a token to the blacklist.
        
        Requirements: 1.5, 10.6
        
        Args:
            jti: JWT ID (unique identifier for the token)
            expires_in: Time until token expires (in seconds)
        """
        redis_client = ext.redis_client
        if not redis_client:
            logger.warning("Redis not available, cannot blacklist token")
            return
        
        try:
            redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{jti}"
            # Set expiration to match token expiration
            redis_client.setex(redis_key, expires_in, '1')
            logger.info(f"Token {jti} added to blacklist")
        except Exception as e:
            logger.error(f"Failed to add token to blacklist: {e}")
    
    @staticmethod
    def is_token_blacklisted(jti: str) -> bool:
        """
        Check if a token is blacklisted.
        
        Requirements: 1.5
        
        Args:
            jti: JWT ID (unique identifier for the token)
            
        Returns:
            True if token is blacklisted, False otherwise
        """
        redis_client = ext.redis_client
        if not redis_client:
            return False
        
        try:
            redis_key = f"{JWTUtils.BLACKLIST_PREFIX}{jti}"
            return redis_client.exists(redis_key) > 0
        except Exception as e:
            logger.error(f"Failed to check token blacklist: {e}")
            return False
    
    @staticmethod
    def blacklist_tokens(access_token: str, refresh_token: str) -> None:
        """
        Blacklist both access and refresh tokens (for logout).
        
        Requirements: 1.5
        
        Args:
            access_token: Access token to blacklist
            refresh_token: Refresh token to blacklist
        """
        try:
            # Decode tokens to get JTI and expiration
            access_payload = decode_token(access_token)
            refresh_payload = decode_token(refresh_token)
            
            # Calculate remaining time until expiration
            now = datetime.utcnow().timestamp()
            
            access_jti = access_payload.get('jti')
            access_exp = access_payload.get('exp')
            if access_jti and access_exp:
                access_expires_in = max(int(access_exp - now), 0)
                JWTUtils.add_token_to_blacklist(access_jti, access_expires_in)
            
            refresh_jti = refresh_payload.get('jti')
            refresh_exp = refresh_payload.get('exp')
            if refresh_jti and refresh_exp:
                refresh_expires_in = max(int(refresh_exp - now), 0)
                JWTUtils.add_token_to_blacklist(refresh_jti, refresh_expires_in)
            
            # Also remove token_id from Redis if it exists
            token_id = refresh_payload.get('token_id')
            redis_client = ext.redis_client
            if token_id and redis_client:
                try:
                    redis_key = f"{JWTUtils.TOKEN_ID_PREFIX}{token_id}"
                    redis_client.delete(redis_key)
                except Exception as e:
                    logger.warning(f"Failed to remove token_id from Redis: {e}")
                    
        except Exception as e:
            logger.error(f"Failed to blacklist tokens: {e}")
    
    @staticmethod
    def get_token_expiration(token: str) -> Optional[int]:
        """
        Get the expiration time of a token.
        
        Args:
            token: JWT token string
            
        Returns:
            Expiration timestamp (Unix time) or None if invalid
        """
        try:
            payload = decode_token(token)
            return payload.get('exp')
        except Exception as e:
            logger.warning(f"Failed to get token expiration: {e}")
            return None
    
    @staticmethod
    def extract_user_info_from_token(token: str) -> Optional[Dict]:
        """
        Extract user information from a token.
        
        Args:
            token: JWT token string
            
        Returns:
            Dictionary with user_id, username, roles, permissions or None
        """
        payload = JWTUtils.verify_token(token)
        if not payload:
            return None
        
        return {
            'user_id': payload.get('sub'),
            'username': payload.get('username'),
            'roles': payload.get('roles', []),
            'permissions': payload.get('permissions', []),
            'type': payload.get('type')
        }


# Helper functions for use in Flask routes
def get_current_user_id() -> Optional[int]:
    """
    Get the current user ID from JWT token.
    
    Returns:
        User ID or None if not authenticated
    """
    try:
        return get_jwt_identity()
    except Exception:
        return None


def get_current_user_info() -> Optional[Dict]:
    """
    Get the current user information from JWT token.
    
    Returns:
        Dictionary with user info or None if not authenticated
    """
    try:
        jwt_data = get_jwt()
        user_id = get_jwt_identity()
        
        return {
            'user_id': user_id,
            'username': jwt_data.get('username'),
            'roles': jwt_data.get('roles', []),
            'permissions': jwt_data.get('permissions', [])
        }
    except Exception:
        return None
