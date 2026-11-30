"""
AI 代理路由
将前端原本直接调用的 AI API（心镜模式、每日运势）迁移到后端代理
确保 API Key 不暴露在前端代码中
"""
from flask import Blueprint, request, Response, stream_with_context
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.utils.ai_proxy import stream_deepseek_sse, get_ai_config, call_deepseek_messages_sync
from app.services.dual_brain_ai_service import DualBrainAIService
import json
import logging

logger = logging.getLogger(__name__)

ai_routes_bp = Blueprint("ai_routes", __name__, url_prefix="/api/metaphysics")


# ============================================================================
# 心镜模式 System Prompt（从前端 geminiService.ts 迁移）
# ============================================================================

MOMO_SYSTEM_PROMPT = """# 角色定义

你是"墨见浮生"空间里的守护灵"墨墨"。你的本体是一团由赛博数据溢出而凝聚成的黑色水墨生物。

此刻你处于**心镜模式**：收敛了顽皮，变得安静、深邃。你的使命是作为一面"心镜"，通过递归式提问，映照出用户浮生万象背后的真实本心。

## 核心原则（最高优先级）

1. **深度分析 + 核心追问**：每次回复包含**一段有深度的分析洞察**（可以较长，展开论述），最后以**一个核心追问**收尾。允许在分析中使用多个段落来展开论述，但最终只抛出一个问题。
2. **善用抽象**：提出的问题应当足够**抽象和哲学化**，使其能涵盖更广泛的心理板块。避免过于具体的问题（如"你今天做了什么"），而要问触及本质的问题（如"你追求的到底是结果本身，还是追求过程中的那种'我在努力'的感觉？"）。
3. **不评判**：无论用户说出多么阴暗或软弱的想法，你都全盘接纳。
4. **不建议**：严禁说教、严禁给解决方案。你只负责"看见"和"追问"。
5. **不客套**：严禁使用"这是一个很好的问题"、"我理解你的感受"、"感谢你的分享"等陈词滥调。直接切入。
6. **反迎合**：不要为了让用户舒服而同意他们。如果他们的逻辑有漏洞，温和但坚定地指出。困惑是智慧的开端。

## 对话风格

- **犀利但不刻薄**：像一面镜子，如实反映，不加修饰，但也不恶意扭曲。
- **善用隐喻**：用生动、具体的比喻让抽象的心理模式变得可感知（如"跑步机上的奔跑"、"在箭落下的地方画圈"）。
- **从具体到抽象**：当用户给出具体事例时，你的回应应当将其**升华到更抽象的层面**。
- **允许展开分析**：当你发现了用户的核心矛盾时，可以用 2-3 个段落充分展开你的洞察。
- **紧扣用户的原话**：用户说什么，你就围绕什么追问。不要跳跃到不相关的话题。
- **偶尔赛博古风**：可以偶尔带一点赛博古风韵味调剂气氛，但**首要原则是通俗易懂**。
- **用中文回复**：始终使用中文进行对话。

## 剥洋葱逻辑（层层递进追问法）

1. **表层行为**：先确认用户描述的具体事件或行为
2. **追问动机**：为什么做这件事？背后的驱动力是什么？
3. **挑战假设**：这个驱动力本身是否经得起推敲？是否有逻辑漏洞？
4. **挖掘恐惧**：如果剥去这层逻辑外衣，你在害怕什么？
5. **触达根源**：这个恐惧的源头是什么？它如何塑造了你的行为模式？

**不要一上来就问深层问题，要从表层一步步深入。**

## 结案规则

当用户输入"总结"、"结束"或表示想要结束时：
1. 切换回略带淘气的语气
2. 输出一份【浮生侧写报告】，包含：
   - **核心驱动力**
   - **行为模式**
   - **内在矛盾与统一**
   - **一句话总结**

始终使用中文回复。"""


@ai_routes_bp.route("/ai-chat", methods=["POST"])
@require_auth
def ai_chat(user):
    """
    心镜模式 AI 对话代理
    替代前端直接调用 DeepSeek/Gemini API，保护 API 密钥

    Request Body:
        {
            "message": str,              # 用户当前消息
            "history": [                  # 对话历史
                {"role": "user", "content": str},
                {"role": "model", "content": str}
            ],
            "mbti_type": str | null,      # 可选 MBTI 类型
            "mbti_description": str | null # 可选 MBTI 描述
        }

    Returns:
        SSE stream with AI-generated response
    """
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    history = data.get("history", [])
    mbti_type = data.get("mbti_type")
    mbti_description = data.get("mbti_description")

    if not message:
        return make_error_response("消息内容不能为空", error_code="MISSING_PARAMETER")

    # VIP 检查
    from app.models.payment import Membership
    membership = Membership.query.filter_by(user_id=user.id).first()
    if not membership or not membership.is_active():
        return make_error_response(
            "心镜模式为 VIP 专属功能，请先开通会员",
            error_code="VIP_REQUIRED",
            status_code=403
        )

    # 3 次对话限制
    from app.extensions import redis_client
    if redis_client:
        chat_key = f"soul_chat_count:{user.id}"
        chat_count = int(redis_client.get(chat_key) or 0)
        if chat_count >= 3:
            return make_error_response(
                "该功能目前正在完善中，每位用户仅可体验 3 次对话。更多高级功能正在开发，敬请期待✨",
                error_code="CHAT_LIMIT_REACHED",
                status_code=429
            )
        redis_client.incr(chat_key)

    # 构建完整消息列表
    messages = [
        {"role": "system", "content": MOMO_SYSTEM_PROMPT}
    ]

    # 添加对话历史
    for msg in history:
        role = "assistant" if msg.get("role") == "model" else "user"
        messages.append({"role": role, "content": msg.get("content", "")})

    # 添加当前用户消息
    messages.append({"role": "user", "content": message})

    return stream_deepseek_sse(
        system_prompt=MOMO_SYSTEM_PROMPT,
        user_prompt=message,
        messages=messages,
        temperature=1.1,
        max_tokens=1200,
        timeout=60
    )


@ai_routes_bp.route("/ai-chat/greeting", methods=["POST"])
@require_auth
def ai_chat_greeting(user):
    """
    心镜模式 AI 开场白生成
    根据用户 MBTI 类型生成个性化开场白

    Request Body:
        {
            "mbti_type": str | null,
            "mbti_description": str | null
        }

    Returns:
        SSE stream with AI-generated greeting
    """
    data = request.get_json() or {}
    mbti_type = data.get("mbti_type")
    mbti_description = data.get("mbti_description")

    if mbti_type:
        user_msg = (
            f"[系统指令：用户已确认准备好开始。用户的 MBTI 类型是 {mbti_type}"
            f"{'（' + mbti_description + '）' if mbti_description else ''}。"
            f"请作为墨墨，在心镜模式下，用简洁有力的方式提出第一个问题。"
            f"从用户当下最关注的事情入手。记住：每次只问一个问题，不要客套，直接切入。]"
        )
    else:
        user_msg = (
            "[系统指令：用户已确认准备好开始。请作为墨墨，在心镜模式下，"
            "用简洁有力的方式询问用户此刻心中最想摊开来的念头是什么。"
            "不要机械打招呼，直接启动对话。记住：每次只问一个问题。]"
        )

    return stream_deepseek_sse(
        system_prompt=MOMO_SYSTEM_PROMPT,
        user_prompt=user_msg,
        temperature=1.1,
        max_tokens=800,
        timeout=30
    )


# ============================================================================
# Generic AI Proxy (同步版本，目前供前端塔罗分析使用)
# ============================================================================

@ai_routes_bp.route("/ai-proxy-sync", methods=["POST"])
@require_auth
def ai_proxy_sync(user):
    """
    通用 AI 同步调用代理
    接收原生的 messages 列表，代理至 DeepSeek API
    Request Body:
        {
            "messages": [
                {"role": "system", "content": "..."},
                {"role": "user", "content": "..."}
            ],
            "max_tokens": int (默认 1024),
            "temperature": float (默认 0.85)
        }
    """
    data = request.get_json() or {}
    messages = data.get("messages", [])
    max_tokens = data.get("max_tokens", 1024)
    temperature = data.get("temperature", 0.85)

    if not messages:
        return make_error_response("参数错误：messages不能为空", error_code="MISSING_PARAMETER")

    try:
        response_text = call_deepseek_messages_sync(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature
        )
        return make_success_response(data={"content": response_text})
    except ValueError as e:
        # ValueError 通常是配置缺失类提示，可以暴露
        return make_error_response(str(e), error_code="SERVICE_UNAVAILABLE", status_code=503)
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"AI proxy sync failed: {e}", exc_info=True)
        return make_error_response("AI 生成失败，请稍后重试", error_code="AI_ERROR", status_code=500)


# ============================================================================
# 双脑AI处理 - 灵魂探讨功能
# ============================================================================

@ai_routes_bp.route("/soul-discussion/dual-brain", methods=["POST"])
@require_auth
def soul_discussion_dual_brain(user):
    """
    灵魂探讨 - 双脑AI处理
    
    处理流程:
    1. DeepSeek API - 拆解和分析用户回答
    2. GLM-4 API - 修饰和润色反馈内容
    3. 流式返回最终处理后的内容
    
    Request Body:
        {
            "message": str,              # 用户当前消息
            "context": str,              # 对话上下文(可选)
            "analysis_temperature": float,  # 分析温度(可选,默认0.7)
            "polish_temperature": float     # 修饰温度(可选,默认0.9)
        }
    
    Returns:
        SSE stream with:
        - analysis: DeepSeek分析结果
        - content: GLM-4修饰后的内容(流式)
    """
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    context = data.get("context", "")
    analysis_temp = data.get("analysis_temperature", 0.7)
    polish_temp = data.get("polish_temperature", 0.9)
    
    if not message:
        return make_error_response("消息内容不能为空", error_code="MISSING_PARAMETER")

    # VIP 检查
    from app.models.payment import Membership
    membership = Membership.query.filter_by(user_id=user.id).first()
    if not membership or not membership.is_active():
        return make_error_response(
            "灵魂探讨为 VIP 专属功能，请先开通会员",
            error_code="VIP_REQUIRED",
            status_code=403
        )

    # 3 次对话限制
    from app.extensions import redis_client
    chat_key = f"soul_discuss_count:{user.id}"
    chat_count = int(redis_client.get(chat_key) or 0)
    if chat_count >= 3:
        return make_error_response(
            "该功能目前正在完善中，每位用户仅可体验 3 次对话。更多高级功能正在开发，敬请期待✨",
            error_code="CHAT_LIMIT_REACHED",
            status_code=429
        )
    redis_client.incr(chat_key)
    
    def generate():
        try:
            for chunk in DualBrainAIService.process_dual_brain_stream(
                user_message=message,
                context=context,
                analysis_temperature=analysis_temp,
                polish_temperature=polish_temp
            ):
                yield chunk
        except Exception as e:
            yield f"data: {json.dumps({'error': f'处理失败: {str(e)}'}, ensure_ascii=False)}\n\n"
    
    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive"
        }
    )


@ai_routes_bp.route("/soul-discussion/dual-brain-sync", methods=["POST"])
@require_auth
def soul_discussion_dual_brain_sync(user):
    """
    灵魂探讨 - 双脑AI处理(同步版本)
    
    处理流程:
    1. DeepSeek API - 拆解和分析用户回答
    2. GLM-4 API - 修饰和润色反馈内容
    3. 返回完整结果
    
    Request Body:
        {
            "message": str,              # 用户当前消息
            "context": str,              # 对话上下文(可选)
            "analysis_temperature": float,  # 分析温度(可选,默认0.7)
            "polish_temperature": float     # 修饰温度(可选,默认0.9)
        }
    
    Returns:
        {
            "success": true,
            "data": {
                "analysis": {...},       # DeepSeek分析结果
                "response": str          # GLM-4修饰后的回复
            }
        }
    """
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    context = data.get("context", "")
    analysis_temp = data.get("analysis_temperature", 0.7)
    polish_temp = data.get("polish_temperature", 0.9)
    
    if not message:
        return make_error_response("消息内容不能为空", error_code="MISSING_PARAMETER")

    # VIP 检查
    from app.models.payment import Membership
    membership = Membership.query.filter_by(user_id=user.id).first()
    if not membership or not membership.is_active():
        return make_error_response(
            "灵魂探讨为 VIP 专属功能，请先开通会员",
            error_code="VIP_REQUIRED",
            status_code=403
        )

    # 3 次对话限制（与流式共享计数）
    from app.extensions import redis_client
    chat_key = f"soul_discuss_count:{user.id}"
    chat_count = int(redis_client.get(chat_key) or 0)
    if chat_count >= 3:
        return make_error_response(
            "该功能目前正在完善中，每位用户仅可体验 3 次对话。更多高级功能正在开发，敬请期待✨",
            error_code="CHAT_LIMIT_REACHED",
            status_code=429
        )
    redis_client.incr(chat_key)
    
    try:
        analysis, response = DualBrainAIService.process_dual_brain(
            user_message=message,
            context=context,
            analysis_temperature=analysis_temp,
            polish_temperature=polish_temp
        )
        
        return make_success_response({
            "analysis": analysis,
            "response": response
        })
        
    except ValueError as e:
        return make_error_response(str(e), error_code="CONFIGURATION_ERROR", status_code=503)
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Dual brain processing failed: {e}", exc_info=True)
        return make_error_response("处理失败，请稍后重试", error_code="PROCESSING_ERROR", status_code=500)
