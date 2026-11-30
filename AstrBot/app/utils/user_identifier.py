"""
User identifier generation and parsing utilities.

This module provides functions to generate and parse user identifiers
that include platform prefixes to ensure isolation between different
messaging platforms (WeCom and WeChat MP).
"""

from typing import Tuple


def generate_user_identifier(platform: str, raw_id: str) -> str:
    """
    Generate a platform-prefixed user identifier.
    
    Args:
        platform: The platform name ('wecom' or 'wechat_mp')
        raw_id: The raw user ID from the platform
        
    Returns:
        A formatted user identifier string in the format 'platform:raw_id'
        
    Raises:
        ValueError: If platform is not supported or raw_id is empty
        
    Examples:
        >>> generate_user_identifier('wecom', 'user123')
        'wecom:user123'
        >>> generate_user_identifier('wechat_mp', 'openid456')
        'wechat_mp:openid456'
    """
    if not raw_id or not raw_id.strip():
        raise ValueError("raw_id cannot be empty")
    
    supported_platforms = ['wecom', 'wechat_mp', 'public', 'web']
    if platform not in supported_platforms:
        raise ValueError(f"Unsupported platform: {platform}. Must be one of {supported_platforms}")
    
    return f"{platform}:{raw_id}"


def parse_user_identifier(identifier: str) -> Tuple[str, str]:
    """
    Parse a user identifier into platform and raw_id components.
    
    Args:
        identifier: A formatted user identifier string (e.g., 'wecom:user123')
        
    Returns:
        A tuple of (platform, raw_id)
        
    Raises:
        ValueError: If identifier format is invalid
        
    Examples:
        >>> parse_user_identifier('wecom:user123')
        ('wecom', 'user123')
        >>> parse_user_identifier('wechat_mp:openid456')
        ('wechat_mp', 'openid456')
    """
    if not identifier or ':' not in identifier:
        raise ValueError(f"Invalid identifier format: {identifier}. Expected 'platform:raw_id'")
    
    parts = identifier.split(':', 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid identifier format: {identifier}. Expected 'platform:raw_id'")
    
    platform, raw_id = parts
    
    if not platform or not raw_id:
        raise ValueError(f"Invalid identifier format: {identifier}. Both platform and raw_id must be non-empty")
    
    supported_platforms = ['wecom', 'wechat_mp', 'public', 'web']
    if platform not in supported_platforms:
        raise ValueError(f"Unsupported platform: {platform}. Must be one of {supported_platforms}")
    
    return platform, raw_id
