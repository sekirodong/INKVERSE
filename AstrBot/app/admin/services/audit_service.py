"""
Audit Service

Provides functionality for logging and querying admin operations.
Requirements: 4.1, 4.2, 4.4, 4.5
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime
from flask import Request
from sqlalchemy import and_, or_
from app.extensions import db
from app.admin.models.audit_log import AuditLog


class AuditService:
    """
    Audit Service for logging and querying admin operations.
    
    This service provides methods to:
    - Log operations with IP address and User-Agent
    - Query logs with filtering and pagination
    """
    
    @staticmethod
    def log(
        user_id: int,
        username: str,
        operation: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        details: Optional[Dict] = None,
        status: str = "success",
        error_message: Optional[str] = None,
        request: Optional[Request] = None
    ) -> None:
        """
        Record an audit log entry.
        
        Args:
            user_id: ID of the user performing the operation
            username: Username of the user performing the operation
            operation: Operation type (create/update/delete/read)
            resource_type: Type of resource being operated on
            resource_id: ID of the resource being operated on
            details: JSON-serializable dictionary with operation details
            status: Operation status (success/failure)
            error_message: Error message if operation failed
            request: Flask request object to extract IP and User-Agent
        
        Requirements: 4.1, 4.2
        """
        import json
        
        # Extract IP address and User-Agent from request
        ip_address = None
        user_agent = None
        if request:
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')[:500]  # Limit to 500 chars
        
        # Convert details to JSON string
        details_json = None
        if details:
            details_json = json.dumps(details, ensure_ascii=False)
        
        # Create audit log entry
        audit_log = AuditLog(
            user_id=user_id,
            username=username,
            operation=operation,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details_json,
            ip_address=ip_address,
            user_agent=user_agent,
            status=status,
            error_message=error_message
        )
        
        try:
            db.session.add(audit_log)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            # Log the error but don't raise - audit logging should not break the main operation
            import traceback
            print(f"Failed to log audit entry: {e}")
            traceback.print_exc()
    
    @staticmethod
    def query(
        user_id: Optional[int] = None,
        operation: Optional[str] = None,
        resource_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[AuditLog], int]:
        """
        Query audit logs with filtering and pagination.
        
        Args:
            user_id: Filter by user ID
            operation: Filter by operation type
            resource_type: Filter by resource type
            start_time: Filter by start time (inclusive)
            end_time: Filter by end time (inclusive)
            page: Page number (1-indexed)
            page_size: Number of items per page
        
        Returns:
            Tuple of (list of audit logs, total count)
        
        Requirements: 4.4, 4.5, 4.6
        """
        # Build query with filters
        query = AuditLog.query
        
        filters = []
        
        if user_id is not None:
            filters.append(AuditLog.user_id == user_id)
        
        if operation:
            filters.append(AuditLog.operation == operation)
        
        if resource_type:
            filters.append(AuditLog.resource_type == resource_type)
        
        if start_time:
            filters.append(AuditLog.created_at >= start_time)
        
        if end_time:
            filters.append(AuditLog.created_at <= end_time)
        
        # Apply filters
        if filters:
            query = query.filter(and_(*filters))
        
        # Get total count before pagination
        total = query.count()
        
        # Apply ordering (descending by created_at - most recent first)
        query = query.order_by(AuditLog.created_at.desc())
        
        # Apply pagination
        offset = (page - 1) * page_size
        logs = query.offset(offset).limit(page_size).all()
        
        return logs, total
