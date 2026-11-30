"""
塔罗会话管理路由
从 metaphysics.py 拆分出来的独立路由模块
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
import random
import os
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

tarot_session_bp = Blueprint("tarot_session", __name__, url_prefix="/api/metaphysics")

# 牌库数据缓存（模块级别，进程生命周期内只加载一次）
_cards_cache = None

def _load_cards_data():
    """懒加载增强版牌库数据，缓存到模块变量中"""
    global _cards_cache
    if _cards_cache is None:
        from flask import current_app
        data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards_enhanced.json')
        with open(data_path, 'r', encoding='utf-8') as f:
            _cards_cache = json.load(f)
        logger.info(f"Loaded {len(_cards_cache)} tarot cards from enhanced data")
    return _cards_cache


# 情感关键词映射
EMOTION_KEYWORDS = {
    'positive': ['开心', '高兴', '期待', '希望', '兴奋', '满足', '感谢', '幸福'],
    'negative': ['难过', '伤心', '失望', '痛苦', '后悔', '愤怒', '生气', '讨厌'],
    'anxious': ['焦虑', '担心', '害怕', '紧张', '不安', '恐惧', '慌'],
    'confused': ['迷茫', '困惑', '不知道', '纠结', '犹豫', '为什么', '搞不懂'],
    'hopeful': ['期待', '希望', '相信', '可能', '会好', '转机'],
    'neutral': []
}

# 安全风险关键词
SAFETY_KEYWORDS = {
    'severe': ['自杀', '死亡', '不想活', '结束生命', '了断', '寻死'],
    'moderate': ['崩溃', '绝望', '没有意义', '活不下去']
}


def analyze_emotion(message: str) -> dict:
    """分析用户消息的情感状态"""
    lower_message = message.lower()
    detected_type = 'neutral'
    max_matches = 0

    for emotion, keywords in EMOTION_KEYWORDS.items():
        matches = sum(1 for kw in keywords if kw in lower_message)
        if matches > max_matches:
            max_matches = matches
            detected_type = emotion

    intensity = 5
    if max_matches > 0:
        intensity = min(10, 5 + max_matches * 2)
    if '!' in message or '！' in message:
        intensity = min(10, intensity + 1)

    return {'type': detected_type, 'intensity': intensity}


def check_safety_risk(message: str) -> dict:
    """检查安全风险"""
    for kw in SAFETY_KEYWORDS['severe']:
        if kw in message:
            return {'level': 'severe', 'category': 'suicidal'}

    for kw in SAFETY_KEYWORDS['moderate']:
        if kw in message:
            return {'level': 'moderate', 'category': 'distress'}

    return {'level': 'safe', 'category': None}


@tarot_session_bp.route("/tarot/session", methods=["POST"])
@require_auth
def create_tarot_session(user):
    """创建塔罗会话，初始化新的占卜会话，存储到Redis"""
    from app.extensions import redis_client
    import json
    import uuid

    data = request.get_json() or {}
    domain = data.get("domain", "spirit")
    initial_question = data.get("initial_question", "")
    mode = data.get("mode", "conversation")

    valid_domains = ['love', 'career', 'wealth', 'spirit']
    if domain not in valid_domains:
        domain = 'spirit'

    valid_modes = ['daily', 'inquiry', 'conversation', 'celtic_cross']
    if mode not in valid_modes:
        mode = 'conversation'

    session_id = f"tarot_{user.id}_{uuid.uuid4().hex[:12]}"

    max_draws = {
        'daily': 1, 'inquiry': 5,
        'conversation': 7, 'celtic_cross': 10
    }.get(mode, 7)

    session_data = {
        "session_id": session_id,
        "user_id": user.id,
        "domain": domain,
        "mode": mode,
        "initial_question": initial_question,
        "cards": [],
        "messages": [],
        "emotion_history": [],
        "current_emotion": {"type": "neutral", "intensity": 5},
        "draw_count": 0,
        "max_draws": max_draws,
        "topics": [initial_question] if initial_question else [],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }

    redis_key = f"tarot:session:{session_id}"
    redis_client.setex(redis_key, 86400, json.dumps(session_data))

    return make_success_response(data={
        "session_id": session_id,
        "domain": domain,
        "mode": mode,
        "max_draws": max_draws,
        "created_at": session_data["created_at"]
    })


@tarot_session_bp.route("/tarot/session/<session_id>", methods=["GET"])
@require_auth
def get_tarot_session(user, session_id: str):
    """获取塔罗会话状态"""
    from app.extensions import redis_client
    import json

    redis_key = f"tarot:session:{session_id}"
    session_json = redis_client.get(redis_key)

    if not session_json:
        return make_error_response("会话不存在或已过期", error_code="SESSION_NOT_FOUND")

    session_data = json.loads(session_json)

    if session_data.get("user_id") != user.id:
        return make_error_response("无权访问此会话", error_code="FORBIDDEN")

    return make_success_response(data=session_data)


@tarot_session_bp.route("/tarot/session/<session_id>/message", methods=["POST"])
@require_auth
def send_tarot_message(user, session_id: str):
    """发送消息到塔罗会话，自动分析情感、检测安全风险、判断是否需要抽牌"""
    from app.extensions import redis_client
    import json

    data = request.get_json() or {}
    content = data.get("content", "").strip()

    if not content:
        return make_error_response("消息内容不能为空", error_code="MISSING_PARAMETER")

    redis_key = f"tarot:session:{session_id}"
    session_json = redis_client.get(redis_key)

    if not session_json:
        return make_error_response("会话不存在或已过期", error_code="SESSION_NOT_FOUND")

    session_data = json.loads(session_json)

    if session_data.get("user_id") != user.id:
        return make_error_response("无权访问此会话", error_code="FORBIDDEN")

    emotion = analyze_emotion(content)
    session_data["emotion_history"].append(session_data["current_emotion"])
    session_data["current_emotion"] = emotion

    safety = check_safety_risk(content)
    safety_response = None

    if safety["level"] == "severe":
        safety_response = "💙 亲爱的，墨墨感受到了你心中沉甸甸的重量。你此刻的感受是真实的，你的痛苦值得被认真对待。生命的每一刻都有它的意义，即使此刻你看不到。如果你需要一个温暖的声音，请拨打心理援助热线：400-161-9995。墨墨会一直在这里陪伴你 🌙"
    elif safety["level"] == "moderate":
        safety_response = "🌙 墨墨感受到了你内心正在经历的风暴。这些感受都是真实的，你不需要假装坚强。但墨墨想告诉你，黎明前的夜最是深沉，而你正在走过的这段路，未来的你会感激现在的你。墨墨愿意倾听你想说的一切 ✨"

    should_draw = False
    card_type = None
    draw_count = session_data["draw_count"]
    max_draws = session_data["max_draws"]

    if draw_count < max_draws:
        if any(kw in content for kw in ['怎么办', '该怎样', '建议', '应该', '怎么做']):
            should_draw = True
            card_type = 'advice'
        elif any(kw in content for kw in ['害怕', '难过', '焦虑', '担心', '不安', '痛苦']):
            should_draw = True
            card_type = 'comfort'
        elif any(kw in content for kw in ['还有呢', '继续', '然后呢', '更多']):
            should_draw = random.random() < 0.5
            card_type = 'random' if should_draw else None

    session_data["messages"].append({
        "role": "user",
        "content": content,
        "timestamp": datetime.now().isoformat()
    })

    session_data["updated_at"] = datetime.now().isoformat()
    redis_client.setex(redis_key, 86400, json.dumps(session_data))

    return make_success_response(data={
        "emotion": emotion,
        "safety_check": {"level": safety["level"], "response": safety_response},
        "should_draw": should_draw,
        "card_type": card_type,
        "draw_count": draw_count,
        "max_draws": max_draws
    })


@tarot_session_bp.route("/tarot/session/<session_id>/draw", methods=["POST"])
@require_auth
def draw_tarot_card(user, session_id: str):
    """在会话中抽取塔罗牌"""
    from app.extensions import redis_client
    import json

    data = request.get_json() or {}
    card_type = data.get("card_type", "random")

    redis_key = f"tarot:session:{session_id}"
    session_json = redis_client.get(redis_key)

    if not session_json:
        return make_error_response("会话不存在或已过期", error_code="SESSION_NOT_FOUND")

    session_data = json.loads(session_json)

    if session_data.get("user_id") != user.id:
        return make_error_response("无权访问此会话", error_code="FORBIDDEN")

    if session_data["draw_count"] >= session_data["max_draws"]:
        return make_error_response(
            f"已达到最大抽牌数 ({session_data['max_draws']})",
            error_code="MAX_DRAWS_REACHED"
        )

    drawn_ids = [c.get("id") for c in session_data["cards"] if c.get("id")]

    # 加载增强版塔罗牌库数据（使用模块缓存）
    try:
        all_cards = _load_cards_data()
    except FileNotFoundError:
        return make_error_response("塔罗牌数据文件不存在", error_code="DATA_NOT_FOUND", status_code=500)

    # 首次迭代只使用大阿卡纳卡牌数据（如果需要，或者直接全库使用）
    # 由于原始抽牌仅抽取大阿尔卡纳 0-21号牌，我们可以暂时只筛选 major 牌进行抽取
    available_cards = [c for c in all_cards if c.get("id") not in drawn_ids and c.get("arcana") == "major"]

    if not available_cards:
        return make_error_response("牌库已空", error_code="DECK_EMPTY")

    card = {**random.choice(available_cards)}  # 浅拷贝，避免污染原始数据
    card["is_reversed"] = random.random() < 0.3
    card["card_type"] = card_type
    card["drawn_at"] = datetime.now().isoformat()

    session_data["cards"].append(card)
    session_data["draw_count"] += 1
    session_data["updated_at"] = datetime.now().isoformat()

    redis_client.setex(redis_key, 86400, json.dumps(session_data))

    return make_success_response(data={
        "card": card,
        "draw_count": session_data["draw_count"],
        "remaining_draws": session_data["max_draws"] - session_data["draw_count"]
    })


@tarot_session_bp.route("/tarot/session/<session_id>/summary", methods=["GET"])
@require_auth
def get_tarot_session_summary(user, session_id: str):
    """获取塔罗会话总结"""
    from app.extensions import redis_client
    import json

    redis_key = f"tarot:session:{session_id}"
    session_json = redis_client.get(redis_key)

    if not session_json:
        return make_error_response("会话不存在或已过期", error_code="SESSION_NOT_FOUND")

    session_data = json.loads(session_json)

    if session_data.get("user_id") != user.id:
        return make_error_response("无权访问此会话", error_code="FORBIDDEN")

    created = datetime.fromisoformat(session_data["created_at"])
    duration = int((datetime.now() - created).total_seconds() / 60)

    emotion_history = session_data.get("emotion_history", [])
    trend = "stable"
    if len(emotion_history) >= 2:
        positive_types = ['positive', 'hopeful']
        negative_types = ['negative', 'anxious']
        trend_score = 0
        for i in range(1, len(emotion_history)):
            prev = emotion_history[i-1].get("type", "neutral")
            curr = emotion_history[i].get("type", "neutral")
            prev_score = 1 if prev in positive_types else (-1 if prev in negative_types else 0)
            curr_score = 1 if curr in positive_types else (-1 if curr in negative_types else 0)
            trend_score += curr_score - prev_score

        if trend_score > 0:
            trend = "improving"
        elif trend_score < 0:
            trend = "declining"

    card_names = [c.get("name", "未知") for c in session_data.get("cards", [])]

    summary = f"""🔮 本次心灵探索总结

⏱️ 探索时长：{duration}分钟
🃏 共抽取{len(card_names)}张牌：{', '.join(card_names) if card_names else '无'}
💭 探讨话题：{', '.join(session_data.get('topics', [])[:3])}
🌿 情绪旅程：{'从迷雾中渐渐看到了光 ✨' if trend == 'improving' else '经历了内心的波浪，但每一次波动都是成长的印记 🌙' if trend == 'declining' else '保持着稳定而清晰的节奏 ⚖️'}

🌟 墨墨寄语：感谢你愿意打开心门，与牌面来一次诚实的对话。记住，你每一次的探索都不会白费——那些在牌面中被看见的力量，已经在你心里生根了 💫"""

    return make_success_response(data={
        "summary": summary,
        "duration_minutes": duration,
        "cards_drawn": len(card_names),
        "emotion_trend": trend,
        "topics": session_data.get("topics", [])
    })


@tarot_session_bp.route("/tarot/session/<session_id>", methods=["DELETE"])
@require_auth
def end_tarot_session(user, session_id: str):
    """结束塔罗会话"""
    from app.extensions import redis_client
    import json

    redis_key = f"tarot:session:{session_id}"
    session_json = redis_client.get(redis_key)

    if not session_json:
        return make_error_response("会话不存在或已过期", error_code="SESSION_NOT_FOUND")

    session_data = json.loads(session_json)

    if session_data.get("user_id") != user.id:
        return make_error_response("无权访问此会话", error_code="FORBIDDEN")

    redis_client.delete(redis_key)

    return make_success_response(data={"message": "会话已结束"})
