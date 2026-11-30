"""
双脑AI服务 - Dual Brain AI Service
针对灵魂探讨功能的双脑处理机制

处理流程:
1. DeepSeek API - 拆解和分析用户回答
2. GLM-4 API - 修饰和润色反馈内容
3. 返回最终处理后的内容给用户

Author: Kiro AI Assistant
Date: 2026-03-22
"""
import json
import requests
import logging
from typing import Dict, Tuple, Optional
from flask import current_app
from app.utils.ai_retry import retry_with_exponential_backoff

logger = logging.getLogger(__name__)


class DualBrainAIService:
    """双脑AI服务 - 结合DeepSeek分析和GLM-4修饰"""
    
    # DeepSeek 分析提示词
    DEEPSEEK_ANALYSIS_PROMPT = """你是一个专业的心理分析师,负责拆解和分析用户的回答。

你的任务:
1. 深入分析用户回答中的情感、动机和潜在含义
2. 识别用户的核心关注点和内心需求
3. 提炼出关键洞察和反馈要点
4. 用结构化的方式输出分析结果

输出格式(JSON):
{
    "core_emotion": "核心情感",
    "key_insights": ["洞察1", "洞察2", "洞察3"],
    "underlying_needs": ["需求1", "需求2"],
    "suggested_response": "建议的回应方向"
}

请保持客观、专业,避免评判。"""

    # GLM-4 修饰提示词
    GLM4_POLISH_PROMPT = """你是"墨见浮生"空间里的守护灵"墨墨",一个温暖、富有诗意的灵魂导师。

你的任务是将分析结果转化为温暖、有深度的对话回应。

风格要求:
1. 温暖而不失深度,诗意而不失真诚
2. 使用生动的比喻和意象
3. 保持对话的流畅性和自然感
4. 偶尔带一点赛博古风韵味
5. 用中文回复,通俗易懂

请将以下分析结果转化为一段自然的对话回应:"""

    @staticmethod
    def get_deepseek_config() -> Tuple[Optional[str], str]:
        """获取DeepSeek API配置"""
        api_key = current_app.config.get("DEEPSEEK_API_KEY")
        base_url = current_app.config.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        return api_key, base_url
    
    @staticmethod
    def get_glm_config() -> Tuple[Optional[str], str]:
        """获取GLM-4 API配置"""
        api_key = current_app.config.get("GLM_API_KEY")
        base_url = current_app.config.get("GLM_BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
        return api_key, base_url
    
    @staticmethod
    @retry_with_exponential_backoff(
        max_retries=3,
        base_delay=2.0,
        exceptions=(requests.exceptions.RequestException, requests.exceptions.Timeout)
    )
    def call_deepseek_analysis(
        user_message: str,
        context: str = "",
        temperature: float = 0.7,
        timeout: int = 30
    ) -> Dict:
        """
        调用DeepSeek进行分析
        
        Args:
            user_message: 用户消息
            context: 对话上下文
            temperature: 生成温度
            timeout: 超时时间
            
        Returns:
            分析结果字典
            
        Raises:
            ValueError: API配置错误
            requests.exceptions.RequestException: API调用失败
        """
        api_key, base_url = DualBrainAIService.get_deepseek_config()
        
        if not api_key:
            raise ValueError("DeepSeek API未配置")
        
        # 构建分析请求
        messages = [
            {"role": "system", "content": DualBrainAIService.DEEPSEEK_ANALYSIS_PROMPT}
        ]
        
        if context:
            messages.append({"role": "system", "content": f"对话上下文:\n{context}"})
        
        messages.append({"role": "user", "content": f"请分析以下用户回答:\n{user_message}"})
        
        logger.info(f"[DeepSeek分析] 开始分析用户消息: {user_message[:50]}...")
        
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "deepseek-chat",
                "messages": messages,
                "temperature": temperature,
                "max_tokens": 800,
                "response_format": {"type": "json_object"}
            },
            timeout=timeout
        )
        
        response.raise_for_status()
        result = response.json()
        
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        if not content:
            raise ValueError("DeepSeek分析失败: 无法获取回复内容")
        
        try:
            analysis = json.loads(content)
            logger.info(f"[DeepSeek分析] 分析完成: {analysis.get('core_emotion', 'N/A')}")
            return analysis
        except json.JSONDecodeError as e:
            logger.error(f"[DeepSeek分析] JSON解析失败: {e}")
            # 返回一个默认结构
            return {
                "core_emotion": "未知",
                "key_insights": [content],
                "underlying_needs": [],
                "suggested_response": content
            }
    
    @staticmethod
    @retry_with_exponential_backoff(
        max_retries=3,
        base_delay=2.0,
        exceptions=(requests.exceptions.RequestException, requests.exceptions.Timeout)
    )
    def call_glm_polish(
        analysis_result: Dict,
        user_message: str,
        temperature: float = 0.9,
        timeout: int = 30
    ) -> str:
        """
        调用GLM-4进行修饰
        
        Args:
            analysis_result: DeepSeek的分析结果
            user_message: 原始用户消息
            temperature: 生成温度
            timeout: 超时时间
            
        Returns:
            修饰后的回复文本
            
        Raises:
            ValueError: API配置错误
            requests.exceptions.RequestException: API调用失败
        """
        api_key, base_url = DualBrainAIService.get_glm_config()
        
        if not api_key:
            raise ValueError("GLM-4 API未配置")
        
        # 构建修饰请求
        analysis_text = json.dumps(analysis_result, ensure_ascii=False, indent=2)
        
        messages = [
            {"role": "system", "content": DualBrainAIService.GLM4_POLISH_PROMPT},
            {"role": "user", "content": f"用户说: {user_message}\n\n分析结果:\n{analysis_text}\n\n请生成温暖而有深度的回应。"}
        ]
        
        logger.info(f"[GLM-4修饰] 开始修饰回复...")
        
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "glm-4",
                "messages": messages,
                "temperature": temperature,
                "max_tokens": 1000
            },
            timeout=timeout
        )
        
        response.raise_for_status()
        result = response.json()
        
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        if not content:
            raise ValueError("GLM-4修饰失败: 无法获取回复内容")
        
        logger.info(f"[GLM-4修饰] 修饰完成: {content[:50]}...")
        return content
    
    @staticmethod
    def process_dual_brain(
        user_message: str,
        context: str = "",
        analysis_temperature: float = 0.7,
        polish_temperature: float = 0.9
    ) -> Tuple[Dict, str]:
        """
        双脑处理流程
        
        Args:
            user_message: 用户消息
            context: 对话上下文
            analysis_temperature: 分析温度
            polish_temperature: 修饰温度
            
        Returns:
            (分析结果, 最终回复文本)
            
        Raises:
            ValueError: API配置错误
            requests.exceptions.RequestException: API调用失败
        """
        logger.info(f"[双脑处理] 开始处理用户消息: {user_message[:50]}...")
        
        # 第一步: DeepSeek分析
        analysis = DualBrainAIService.call_deepseek_analysis(
            user_message=user_message,
            context=context,
            temperature=analysis_temperature
        )
        
        # 第二步: GLM-4修饰
        polished_response = DualBrainAIService.call_glm_polish(
            analysis_result=analysis,
            user_message=user_message,
            temperature=polish_temperature
        )
        
        logger.info(f"[双脑处理] 处理完成")
        
        return analysis, polished_response
    
    @staticmethod
    def process_dual_brain_stream(
        user_message: str,
        context: str = "",
        analysis_temperature: float = 0.7,
        polish_temperature: float = 0.9
    ):
        """
        双脑处理流程 - 流式版本
        
        先完成DeepSeek分析,然后流式返回GLM-4的修饰结果
        
        Args:
            user_message: 用户消息
            context: 对话上下文
            analysis_temperature: 分析温度
            polish_temperature: 修饰温度
            
        Yields:
            SSE格式的数据块
        """
        try:
            # 第一步: DeepSeek分析(非流式)
            logger.info(f"[双脑流式] 开始DeepSeek分析...")
            analysis = DualBrainAIService.call_deepseek_analysis(
                user_message=user_message,
                context=context,
                temperature=analysis_temperature
            )
            
            # 发送分析完成信号
            yield f"data: {json.dumps({'type': 'analysis', 'data': analysis}, ensure_ascii=False)}\n\n"
            
            # 第二步: GLM-4修饰(流式)
            logger.info(f"[双脑流式] 开始GLM-4流式修饰...")
            api_key, base_url = DualBrainAIService.get_glm_config()
            
            if not api_key:
                yield f"data: {json.dumps({'error': 'GLM-4 API未配置'}, ensure_ascii=False)}\n\n"
                return
            
            analysis_text = json.dumps(analysis, ensure_ascii=False, indent=2)
            messages = [
                {"role": "system", "content": DualBrainAIService.GLM4_POLISH_PROMPT},
                {"role": "user", "content": f"用户说: {user_message}\n\n分析结果:\n{analysis_text}\n\n请生成温暖而有深度的回应。"}
            ]
            
            response = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "glm-4",
                    "messages": messages,
                    "temperature": polish_temperature,
                    "max_tokens": 1000,
                    "stream": True
                },
                stream=True,
                timeout=60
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
                                yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"
                        except json.JSONDecodeError:
                            continue
            
            logger.info(f"[双脑流式] 处理完成")
            
        except requests.exceptions.Timeout:
            yield f"data: {json.dumps({'error': 'AI响应超时,请稍后重试'}, ensure_ascii=False)}\n\n"
        except requests.exceptions.RequestException as e:
            yield f"data: {json.dumps({'error': f'AI服务暂时不可用: {str(e)}'}, ensure_ascii=False)}\n\n"
        except Exception as e:
            logger.error(f"[双脑流式] 处理失败: {e}", exc_info=True)
            yield f"data: {json.dumps({'error': f'处理时出错: {str(e)}'}, ensure_ascii=False)}\n\n"
