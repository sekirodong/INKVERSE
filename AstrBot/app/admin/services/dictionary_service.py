"""
Dictionary Service

Provides dictionary management functionality with Redis caching.

Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 10.1, 10.3, 10.5
"""

from typing import List, Optional, Tuple, Dict
from app.extensions import db
import app.extensions as ext
from app.admin.models.dictionary import Dictionary
import json


class DictionaryService:
    """
    Dictionary Management Service.
    
    Provides methods for:
    - CRUD operations on dictionary items
    - Redis caching for performance
    - Type-based querying
    - Enable/disable status management
    """
    
    # Cache TTL for dictionary data (24 hours)
    CACHE_TTL = 86400
    
    @staticmethod
    def get_by_type(dict_type: str) -> Tuple[List[Dict], Optional[str]]:
        """
        Get dictionary items by type with Redis caching.
        
        Cache strategy:
        1. Try to read from Redis: dict:{type}
        2. If cache miss, read from MySQL database
        3. Write to Redis with 24-hour expiration
        
        Args:
            dict_type: Dictionary type
        
        Returns:
            Tuple of (list of dictionary items, error message)
        
        Requirements: 3.3, 3.4, 10.1
        """
        try:
            redis_client = ext.redis_client
            # Try to get from cache
            if redis_client:
                cache_key = f"dict:{dict_type}"
                cached = redis_client.get(cache_key)
                if cached:
                    return json.loads(cached), None
            
            # Get from database
            items = Dictionary.query.filter_by(
                type=dict_type,
                is_deleted=False
            ).order_by(Dictionary.sort_order, Dictionary.id).all()
            
            # Convert to dict list
            result = [item.to_dict() for item in items]
            
            # Cache the result
            if redis_client:
                cache_key = f"dict:{dict_type}"
                redis_client.setex(
                    cache_key,
                    DictionaryService.CACHE_TTL,
                    json.dumps(result, ensure_ascii=False)
                )
            
            return result, None
        except Exception as e:
            return [], str(e)
    
    @staticmethod
    def get_all(page: int = 1, page_size: int = 20) -> Tuple[List[Dict], int, Optional[str]]:
        """
        Get all dictionary items with pagination.
        
        Args:
            page: Page number (starting from 1)
            page_size: Items per page
        
        Returns:
            Tuple of (list of dictionary items, total count, error message)
        
        Requirements: 3.2
        """
        try:
            # Query with pagination
            query = Dictionary.query.filter_by(is_deleted=False).order_by(
                Dictionary.type, Dictionary.sort_order, Dictionary.id
            )
            
            total = query.count()
            items = query.offset((page - 1) * page_size).limit(page_size).all()
            
            # Convert to dict list
            result = [item.to_dict() for item in items]
            
            return result, total, None
        except Exception as e:
            return [], 0, str(e)
    
    @staticmethod
    def create(
        dict_type: str,
        code: str,
        label: str,
        value: Optional[str] = None,
        sort_order: int = 0,
        is_enabled: bool = True,
        remark: Optional[str] = None
    ) -> Tuple[Optional[Dictionary], Optional[str]]:
        """
        Create a dictionary item and clear cache.
        
        Operations:
        1. Write to database
        2. Delete Redis cache: dict:{type}
        
        Args:
            dict_type: Dictionary type
            code: Dictionary code (unique within type)
            label: Display label
            value: Dictionary value
            sort_order: Sort order
            is_enabled: Whether enabled
            remark: Additional remarks
        
        Returns:
            Tuple of (created dictionary, error message)
        
        Requirements: 3.1, 3.5, 10.5
        """
        try:
            # Check if code already exists for this type
            existing = Dictionary.query.filter_by(
                type=dict_type,
                code=code,
                is_deleted=False
            ).first()
            
            if existing:
                return None, f"字典项 {dict_type}:{code} 已存在"
            
            # Create dictionary item
            dictionary = Dictionary(
                type=dict_type,
                code=code,
                label=label,
                value=value,
                sort_order=sort_order,
                is_enabled=is_enabled,
                remark=remark
            )
            
            db.session.add(dictionary)
            db.session.commit()
            
            # Clear cache
            DictionaryService._clear_cache(dict_type)
            
            return dictionary, None
            
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get(dict_id: int) -> Optional[Dictionary]:
        """
        Get dictionary item by ID.
        
        Args:
            dict_id: Dictionary ID
        
        Returns:
            Dictionary object or None
        
        Requirements: 3.2
        """
        return Dictionary.query.filter_by(
            id=dict_id,
            is_deleted=False
        ).first()
    
    @staticmethod
    def update(
        dict_id: int,
        **kwargs
    ) -> Tuple[bool, Optional[str]]:
        """
        Update dictionary item and clear cache.
        
        Operations:
        1. Update database
        2. Delete Redis cache: dict:{type}
        
        Args:
            dict_id: Dictionary ID
            **kwargs: Fields to update
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 3.2, 3.5, 10.5
        """
        try:
            dictionary = Dictionary.query.filter_by(
                id=dict_id,
                is_deleted=False
            ).first()
            
            if not dictionary:
                return False, "字典项不存在"
            
            # Update fields
            if 'code' in kwargs:
                # Check if new code is unique within type
                existing = Dictionary.query.filter(
                    Dictionary.type == dictionary.type,
                    Dictionary.code == kwargs['code'],
                    Dictionary.id != dict_id,
                    Dictionary.is_deleted == False
                ).first()
                if existing:
                    return False, f"字典代码 {kwargs['code']} 已存在"
                dictionary.code = kwargs['code']
            
            if 'label' in kwargs:
                dictionary.label = kwargs['label']
            
            if 'value' in kwargs:
                dictionary.value = kwargs['value']
            
            if 'sort_order' in kwargs:
                dictionary.sort_order = kwargs['sort_order']
            
            if 'is_enabled' in kwargs:
                dictionary.is_enabled = kwargs['is_enabled']
            
            if 'remark' in kwargs:
                dictionary.remark = kwargs['remark']
            
            db.session.commit()
            
            # Clear cache
            DictionaryService._clear_cache(dictionary.type)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def delete(dict_id: int) -> Tuple[bool, Optional[str]]:
        """
        Soft delete dictionary item and clear cache.
        
        Operations:
        1. Mark is_deleted=True in database
        2. Delete Redis cache: dict:{type}
        
        Args:
            dict_id: Dictionary ID
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 3.2, 3.6, 10.5
        """
        try:
            dictionary = Dictionary.query.filter_by(
                id=dict_id,
                is_deleted=False
            ).first()
            
            if not dictionary:
                return False, "字典项不存在"
            
            dict_type = dictionary.type
            dictionary.is_deleted = True
            db.session.commit()
            
            # Clear cache
            DictionaryService._clear_cache(dict_type)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def toggle_status(dict_id: int) -> Tuple[bool, Optional[str]]:
        """
        Toggle dictionary item enabled status.
        
        Args:
            dict_id: Dictionary ID
        
        Returns:
            Tuple of (success, error message)
        
        Requirements: 3.8
        """
        try:
            dictionary = Dictionary.query.filter_by(
                id=dict_id,
                is_deleted=False
            ).first()
            
            if not dictionary:
                return False, "字典项不存在"
            
            # Toggle status
            dictionary.is_enabled = not dictionary.is_enabled
            db.session.commit()
            
            # Clear cache
            DictionaryService._clear_cache(dictionary.type)
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def _clear_cache(dict_type: str) -> None:
        """
        Clear cache for a dictionary type.
        
        Args:
            dict_type: Dictionary type
        
        Requirements: 10.5
        """
        redis_client = ext.redis_client
        if redis_client:
            cache_key = f"dict:{dict_type}"
            redis_client.delete(cache_key)
