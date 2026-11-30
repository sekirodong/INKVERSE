"""
统一API响应包装器
Unified API Response Wrappers

提供统一的成功和错误响应格式
"""

from flask import jsonify
from typing import Any, Optional, Dict


def make_success_response(data: Any = None, message: str = "success", status_code: int = 200):
    """
    创建成功响应
    
    Args:
        data: 响应数据
        message: 成功消息
        status_code: HTTP状态码
    
    Returns:
        Flask Response对象
    
    Response Format:
    {
        "ok": true,
        "data": {...},
        "message": "success"
    }
    """
    response = {
        'ok': True,
        'message': message
    }
    
    if data is not None:
        response['data'] = data
    
    return jsonify(response), status_code


def make_error_response(
    error: str,
    error_code: str = "ERROR",
    details: Optional[Dict] = None,
    status_code: int = 400
):
    """
    创建错误响应
    
    Args:
        error: 错误描述信息
        error_code: 错误代码
        details: 详细错误信息（可选）
        status_code: HTTP状态码
    
    Returns:
        Flask Response对象
    
    Response Format:
    {
        "ok": false,
        "error": "错误描述",
        "error_code": "ERROR_CODE",
        "details": {...}  // 可选
    }
    """
    response = {
        'ok': False,
        'error': error,
        'error_code': error_code
    }
    
    if details:
        response['details'] = details
    
    return jsonify(response), status_code


def make_paginated_response(
    items: list,
    total: int,
    page: int,
    page_size: int,
    message: str = "success"
):
    """
    创建分页响应
    
    Args:
        items: 当前页数据列表
        total: 总记录数
        page: 当前页码
        page_size: 每页大小
        message: 成功消息
    
    Returns:
        Flask Response对象
    
    Response Format:
    {
        "ok": true,
        "data": {
            "items": [...],
            "pagination": {
                "total": 100,
                "page": 1,
                "page_size": 20,
                "total_pages": 5
            }
        },
        "message": "success"
    }
    """
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    
    return make_success_response({
        'items': items,
        'pagination': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': total_pages
        }
    }, message)
