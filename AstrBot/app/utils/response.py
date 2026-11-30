"""
响应工具函数
提供统一的 API 响应格式
Requirements: 8.2
"""
from flask import jsonify
from typing import Any, Optional, Dict


def make_success_response(
    data: Optional[Any] = None,
    message: Optional[str] = None,
    status_code: int = 200
):
    """
    创建成功响应
    
    Args:
        data: 响应数据（可选）
        message: 成功消息（可选）
        status_code: HTTP 状态码，默认 200
        
    Returns:
        Flask JSON 响应对象
        
    Example:
        >>> make_success_response(data={"user_id": 123}, message="操作成功")
        ({"ok": True, "data": {"user_id": 123}, "message": "操作成功"}, 200)
    """
    response = {"ok": True}
    
    if data is not None:
        response["data"] = data
    
    if message is not None:
        response["message"] = message
    
    return jsonify(response), status_code


def make_error_response(
    error: str,
    error_code: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    status_code: int = 400
):
    """
    创建错误响应
    
    Args:
        error: 错误描述信息
        error_code: 错误代码（可选）
        details: 详细错误信息（可选）
        status_code: HTTP 状态码，默认 400
        
    Returns:
        Flask JSON 响应对象
        
    Example:
        >>> make_error_response("邮箱格式不正确", error_code="VALIDATION_ERROR", status_code=422)
        ({"ok": False, "error": "邮箱格式不正确", "error_code": "VALIDATION_ERROR"}, 422)
    """
    response = {
        "ok": False,
        "error": error
    }
    
    if error_code is not None:
        response["error_code"] = error_code
    
    if details is not None:
        response["details"] = details
    
    return jsonify(response), status_code
