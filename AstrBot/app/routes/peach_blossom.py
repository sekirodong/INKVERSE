"""
桃花潭路由
从 metaphysics.py 拆分出来的独立路由模块
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
import logging

logger = logging.getLogger(__name__)

peach_blossom_bp = Blueprint("peach_blossom", __name__, url_prefix="/api/metaphysics/peach-blossom")


@peach_blossom_bp.route("/profile", methods=["POST"])
@require_auth
def save_peach_blossom_profile(user):
    """
    保存桃花潭用户资料（问卷答案 + 个人档案 + 兴趣标签）
    """
    from app.models.peach_blossom import PeachBlossomProfile
    from app.extensions import db

    data = request.get_json() or {}

    answers = data.get("answers", {})
    profile_data = data.get("profile", {})
    tags = data.get("tags", [])

    if not tags or len(tags) < 3:
        return make_error_response("至少选择3个兴趣标签", error_code="INVALID_PARAMETER")
    if len(tags) > 10:
        return make_error_response("最多选择10个兴趣标签", error_code="INVALID_PARAMETER")

    try:
        profile = PeachBlossomProfile.get_or_create(user.id)

        if answers:
            profile.answers = answers

        profile.location = profile_data.get("location", "")
        profile.height = profile_data.get("height", "")
        profile.education = profile_data.get("education", "")
        profile.job = profile_data.get("job", "")
        profile.bio = profile_data.get("bio", "")

        profile.tags = tags
        profile.is_complete = True

        db.session.commit()

        return make_success_response(profile.to_dict())
    except Exception as e:
        db.session.rollback()
        logger.error(f"保存桃花潭资料失败: {e}", exc_info=True)
        return make_error_response("保存失败，请稍后重试", error_code="INTERNAL_ERROR", status_code=500)


@peach_blossom_bp.route("/profile", methods=["GET"])
@require_auth
def get_peach_blossom_profile(user):
    """获取当前用户的桃花潭资料"""
    from app.models.peach_blossom import PeachBlossomProfile

    profile = PeachBlossomProfile.query.filter_by(user_id=user.id).first()

    if not profile:
        return make_success_response({
            "is_complete": False,
            "tags": [],
            "answers": {},
            "current_stage": 0,
            "stage_data": {},
            "coins_claimed": [],
            "total_stages": PeachBlossomProfile.TOTAL_STAGES
        })

    return make_success_response(profile.to_dict())


@peach_blossom_bp.route("/save-stage", methods=["POST"])
@require_auth
def save_peach_blossom_stage(user):
    """
    保存桃花潭某个阶段的数据，并发放阶段奖励墨币

    Request Body:
    {
        "stage": 1,        // 1-4
        "data": { ... }    // 该阶段的表单数据
    }

    Response:
    {
        "ok": true,
        "data": {
            "current_stage": 1,
            "coins_granted": 50,
            "total_coins_earned": 50,
            "profile": { ... }
        }
    }
    """
    from app.models.peach_blossom import PeachBlossomProfile
    from app.services.ink_coin_service import InkCoinService
    from app.extensions import db

    data = request.get_json() or {}
    stage = data.get("stage")
    stage_data_input = data.get("data", {})

    if not stage or not isinstance(stage, int) or stage < 1 or stage > PeachBlossomProfile.TOTAL_STAGES:
        return make_error_response(
            f"阶段编号必须在 1-{PeachBlossomProfile.TOTAL_STAGES} 之间",
            error_code="INVALID_PARAMETER"
        )

    try:
        profile = PeachBlossomProfile.get_or_create(user.id)

        # 保存阶段数据
        current_stage_data = profile.stage_data or {}
        current_stage_data[f"stage_{stage}"] = stage_data_input
        profile.stage_data = current_stage_data

        # 更新进度（取最大值，允许用户修改之前的阶段）
        if stage > (profile.current_stage or 0):
            profile.current_stage = stage

        # 如果所有阶段完成，标记为 is_complete
        if profile.current_stage >= PeachBlossomProfile.TOTAL_STAGES:
            profile.is_complete = True

        # 不再发放阶段奖励墨币
        
        db.session.commit()

        return make_success_response({
            "current_stage": profile.current_stage,
            "coins_granted": 0,
            "total_coins_earned": 0,
            "profile": profile.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        logger.error(f"保存桃花潭阶段失败: {e}")
        return make_error_response("保存失败，请稍后重试", error_code="INTERNAL_ERROR", status_code=500)


@peach_blossom_bp.route("/progress", methods=["GET"])
@require_auth
def get_peach_blossom_progress(user):
    """
    获取桃花潭当前进度

    Response:
    {
        "ok": true,
        "data": {
            "current_stage": 2,
            "total_stages": 4,
            "is_complete": false,
            "total_coins_earned": 100,
            "remaining_coins": 100,
            "stage_data": { ... }
        }
    }
    """
    from app.models.peach_blossom import PeachBlossomProfile

    profile = PeachBlossomProfile.query.filter_by(user_id=user.id).first()

    if not profile:
        return make_success_response({
            "current_stage": 0,
            "total_stages": PeachBlossomProfile.TOTAL_STAGES,
            "is_complete": False,
            "total_coins_earned": 0,
            "remaining_coins": PeachBlossomProfile.TOTAL_STAGES * PeachBlossomProfile.COINS_PER_STAGE,
            "stage_data": {}
        })

    total_earned = len(profile.coins_claimed or []) * PeachBlossomProfile.COINS_PER_STAGE
    remaining = (PeachBlossomProfile.TOTAL_STAGES - len(profile.coins_claimed or [])) * PeachBlossomProfile.COINS_PER_STAGE

    return make_success_response({
        "current_stage": profile.current_stage or 0,
        "total_stages": PeachBlossomProfile.TOTAL_STAGES,
        "is_complete": profile.is_complete,
        "total_coins_earned": total_earned,
        "remaining_coins": remaining,
        "stage_data": profile.stage_data or {}
    })


@peach_blossom_bp.route("/ai-reading", methods=["POST"])
@require_auth
def generate_peach_blossom_reading(user):
    """
    桃花潭 AI 解读（藏经阁）
    要求用户已完成全部 4 个阶段

    Response:
    {
        "ok": true,
        "data": {
            "reading": "... AI 生成的个性化解读 ..."
        }
    }
    """
    from app.models.peach_blossom import PeachBlossomProfile
    from app.models.soul_report import SoulReport
    from app.utils.ai_proxy import call_deepseek_messages_sync
    from app.extensions import db

    profile = PeachBlossomProfile.query.filter_by(user_id=user.id).first()

    if not profile or not profile.is_complete:
        return make_error_response(
            "请先完成全部 4 个阶段的桃花潭问卷",
            error_code="INCOMPLETE_PROFILE"
        )

    # 检查是否已有缓存的报告
    existing_report = SoulReport.get_user_report(user.id, 'peach_blossom')
    if existing_report and existing_report.ai_summary:
        return make_success_response({
            "reading": existing_report.ai_summary
        })

    # 构建 AI Prompt（优先用 stage_data，兼容老接口只写 answers 的用户）
    stage_data = profile.stage_data or {}
    all_data_str = ""
    if stage_data:
        for i in range(1, PeachBlossomProfile.TOTAL_STAGES + 1):
            sdata = stage_data.get(f"stage_{i}", {})
            if sdata:
                all_data_str += f"\n【第{i}阶段】\n"
                for k, v in sdata.items():
                    all_data_str += f"  {k}: {v}\n"
    elif profile.answers:
        all_data_str = "\n【问卷答案】\n"
        for k, v in profile.answers.items():
            all_data_str += f"  Q{k}: {v}\n"

    profile_str = f"""
用户档案：
  城市: {profile.location or '未填写'}
  身高: {profile.height or '未填写'}
  学校/专业: {profile.education or '未填写'}
  职业: {profile.job or '未填写'}
  自我介绍: {profile.bio or '未填写'}
  兴趣标签: {', '.join(profile.tags or [])}
"""

    prompt = f"""你是一位深谙人际关系的心灵导师"墨墨"。根据以下用户在桃花潭测试中的回答和个人档案，撰写一份**藏经阁个人解读报告**。

{profile_str}

问卷回答详情：
{all_data_str}

请按以下格式撰写解读报告（约 300-500 字）：

【维度一：核心人格画像】
（50-80字，概括用户的社交性格特质）

【维度二：恋爱关系洞察】
（80-120字，分析用户的恋爱模式、吸引力特质和潜在盲区）

【维度三：社交能量分析】
（60-80字，分析用户的社交风格和人际磁场）

【维度四：桃花运势指引】
（80-120字，给出具体的社交建议和桃花运行动指南）

【维度五：墨墨寄语】
（40-60字，温暖鼓励的收尾语）

注意：
- 语气温暖而有洞察力，像是一位了解你的知心朋友
- 具体结合用户的回答内容，避免空泛套话"""

    try:
        content = call_deepseek_messages_sync(
            messages=[
                {"role": "system", "content": "你是桃花潭的心灵导师墨墨，擅长通过问卷分析用户的社交人格和恋爱潜力。"},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.85,
            timeout=120
        )

        # 保存到藏经阁 (SoulReport)
        report = SoulReport.get_or_create(user.id, 'peach_blossom')
        report.ai_summary = content
        report.badge_label = "桃花入局"
        report.report_data = {"completed": True}
        db.session.commit()

        return make_success_response({
            "reading": content
        })

    except Exception as e:
        logger.error(f"桃花潭 AI 解读失败: {e}")
        return make_error_response(
            "AI 解读生成失败，请稍后重试",
            error_code="AI_ERROR",
            status_code=500
        )

