"""
AI Proxy 工具模块
统一封装 DeepSeek/OpenAI 兼容 API 的流式和非流式调用逻辑
所有 AI API 密钥仅在后端使用，前端通过此代理安全调用

优化版本（2026-03-19）：
- 集成缓存机制（预期命中率 30-50%）
- 集成重试机制（指数退避）
- 降级策略支持
"""
import json
import requests
import logging
from flask import Response, stream_with_context, current_app
from app.services.ai_cache_service import AICacheService
from app.utils.ai_retry import retry_with_exponential_backoff

logger = logging.getLogger(__name__)


def get_ai_config():
    """获取 AI API 配置"""
    api_key = current_app.config.get("DEEPSEEK_API_KEY")
    base_url = current_app.config.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    return api_key, base_url


def stream_deepseek_sse(
    system_prompt: str,
    user_prompt: str,
    model: str = "deepseek-chat",
    temperature: float = 0.7,
    max_tokens: int = 1200,
    timeout: int = 60,
    messages: list = None
) -> Response:
    """
    通用 SSE 流式代理：调用 DeepSeek API 并以 SSE 格式流式返回结果
    
    Args:
        system_prompt: 系统提示词
        user_prompt: 用户提示词（如果 messages 为 None，则使用此参数构建消息）
        model: 模型名称
        temperature: 生成温度
        max_tokens: 最大 token 数
        timeout: 超时秒数
        messages: 完整消息列表（如果提供，将忽略 system_prompt 和 user_prompt）
    
    Returns:
        Flask Response (SSE stream)
    """
    from app.utils.response import make_error_response
    
    api_key, base_url = get_ai_config()
    
    if not api_key:
        return make_error_response("AI 服务未配置", error_code="SERVICE_UNAVAILABLE", status_code=503)
    
    # 构建消息列表
    if messages is None:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

    def generate():
        try:
            response = requests.post(
                f"{base_url}/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    "stream": True,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                stream=True,
                timeout=timeout
            )
            
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line:
                    line_str = line.decode("utf-8")
                    if line_str.startswith("data: "):
                        data_str = line_str[6:]
                        if data_str.strip() == "[DONE]":
                            yield "data: [DONE]\n\n"
                            break
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk.get("choices", [{}])[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                        except json.JSONDecodeError:
                            continue
                            
        except requests.exceptions.Timeout:
            yield f"data: {json.dumps({'error': 'AI 响应超时，请稍后重试'}, ensure_ascii=False)}\n\n"
        except requests.exceptions.RequestException as e:
            yield f"data: {json.dumps({'error': f'AI 服务暂时不可用: {str(e)}'}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': f'生成时出错: {str(e)}'}, ensure_ascii=False)}\n\n"
    
    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )


@retry_with_exponential_backoff(
    max_retries=3,
    base_delay=2.0,
    exceptions=(requests.exceptions.RequestException, requests.exceptions.Timeout)
)
def call_deepseek_sync(
    system_prompt: str,
    user_prompt: str,
    model: str = "deepseek-chat",
    temperature: float = 0.7,
    max_tokens: int = 500,
    timeout: int = 30,
    use_cache: bool = True
) -> str:
    """
    同步调用 DeepSeek API，返回完整文本结果
    
    优化版本：集成缓存和重试机制
    
    Args:
        system_prompt: 系统提示词
        user_prompt: 用户提示词
        model: 模型名称
        temperature: 生成温度
        max_tokens: 最大 token 数
        timeout: 超时秒数
        use_cache: 是否使用缓存（默认 True）
    
    Returns:
        AI 生成的文本内容
        
    Raises:
        ValueError: API Key 未配置
        requests.exceptions.RequestException: API 调用失败（重试后仍失败）
    """
    # 1. 尝试从缓存获取
    if use_cache:
        cached = AICacheService.get_cached_response(user_prompt, model, temperature)
        if cached:
            logger.info(f"AI cache hit, saved API call")
            return cached
    
    # 2. 缓存未命中，调用 API
    api_key, base_url = get_ai_config()
    
    if not api_key:
        raise ValueError("AI 服务未配置")
    
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "stream": False,
            "temperature": temperature,
            "max_tokens": max_tokens
        },
        timeout=timeout
    )
    response.raise_for_status()
    
    result = response.json()
    text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    if not text:
        raise ValueError("AI 生成失败：无法获取回复内容")
    
    # 3. 缓存响应
    if use_cache:
        AICacheService.cache_response(user_prompt, model, temperature, text)
        logger.info(f"Cached AI response for future use")
    
    return text


@retry_with_exponential_backoff(
    max_retries=3,
    base_delay=2.0,
    exceptions=(requests.exceptions.RequestException, requests.exceptions.Timeout)
)
def call_deepseek_messages_sync(
    messages: list,
    model: str = "deepseek-chat",
    temperature: float = 0.85,
    max_tokens: int = 1024,
    timeout: int = 300
) -> str:
    """
    同步调用 DeepSeek API，接受原生 messages 列表
    """
    api_key, base_url = get_ai_config()
    
    if not api_key:
        raise ValueError("AI 服务未配置")
    
    response = requests.post(
        f"{base_url}/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model,
            "messages": messages,
            "stream": False,
            "temperature": temperature,
            "max_tokens": max_tokens
        },
        timeout=timeout
    )
    response.raise_for_status()
    
    result = response.json()
    text = result.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    if not text:
        raise ValueError("AI 生成失败：无法获取回复内容")
    
    return text
