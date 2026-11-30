"""
灵魂卷轴路由
从 metaphysics.py 拆分出来的独立路由模块
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.utils.ai_proxy import call_deepseek_sync
from datetime import datetime

soul_report_bp = Blueprint("soul_report", __name__, url_prefix="/api/metaphysics")


@soul_report_bp.route("/soul-reports", methods=["GET"])
@require_auth
def get_soul_reports(user):
    """获取当前用户所有灵魂卷轴报告"""
    from app.models.soul_report import SoulReport

    reports = SoulReport.get_user_reports(user.id)
    return make_success_response({
        "reports": [r.to_dict() for r in reports]
    })


@soul_report_bp.route("/soul-reports/<report_type>", methods=["GET"])
@require_auth
def get_soul_report(user, report_type: str):
    """获取指定类型的灵魂卷轴报告"""
    from app.models.soul_report import SoulReport

    if report_type not in SoulReport.VALID_TYPES:
        return make_error_response("无效的报告类型", error_code="INVALID_PARAMETER")

    report = SoulReport.get_user_report(user.id, report_type)
    if not report:
        return make_success_response({"exists": False})

    result = report.to_dict()
    result["exists"] = True
    return make_success_response(result)


@soul_report_bp.route("/soul-reports/<report_type>/check", methods=["GET"])
@require_auth
def check_soul_report(user, report_type: str):
    """检查是否已有该类型的报告（用于重入检测）"""
    from app.models.soul_report import SoulReport

    if report_type not in SoulReport.VALID_TYPES:
        return make_error_response("无效的报告类型", error_code="INVALID_PARAMETER")

    report = SoulReport.get_user_report(user.id, report_type)
    if report:
        return make_success_response({
            "exists": True,
            "badge_label": report.badge_label,
            "created_at": report.created_at.isoformat() if report.created_at else None
        })
    else:
        return make_success_response({
            "exists": False,
            "badge_label": None,
            "created_at": None
        })


@soul_report_bp.route("/soul-reports/<report_type>", methods=["POST"])
@require_auth
def save_soul_report(user, report_type: str):
    """保存/更新指定类型的灵魂卷轴报告（upsert）"""
    from app.models.soul_report import SoulReport
    from app.extensions import db

    if report_type not in SoulReport.VALID_TYPES:
        return make_error_response("无效的报告类型", error_code="INVALID_PARAMETER")

    data = request.get_json() or {}

    ai_summary = data.get("ai_summary", "")
    if not ai_summary:
        return make_error_response("AI 总结不能为空", error_code="MISSING_PARAMETER")

    try:
        report = SoulReport.get_or_create(user.id, report_type)
        report.report_data = data.get("report_data", {})
        report.ai_summary = ai_summary
        report.badge_label = data.get("badge_label", "")
        report.updated_at = datetime.utcnow()

        db.session.commit()
        return make_success_response(report.to_dict())
    except Exception as e:
        db.session.rollback()
        return make_error_response(
            f"保存报告失败: {str(e)}",
            error_code="INTERNAL_ERROR",
            status_code=500
        )


@soul_report_bp.route("/soul-reports/peach-portrait", methods=["POST"])
@require_auth
def generate_peach_portrait(user):
    """桃花潭 AI 人格画像生成（非流式，直接返回）"""
    from app.models.soul_report import SoulReport
    from app.extensions import db
    import requests as http_requests

    data = request.get_json() or {}
    answers = data.get("answers", {})
    tags = data.get("tags", [])
    profile = data.get("profile", {})

    if not answers:
        return make_error_response("问卷答案不能为空", error_code="MISSING_PARAMETER")

    # 构建答案摘要
    answer_summary_parts = []
    for q_id in sorted(answers.keys(), key=lambda x: int(x)):
        answer_summary_parts.append(f"Q{q_id}: {answers[q_id]}")
    answer_text = ", ".join(answer_summary_parts[:20])
    if len(answers) > 20:
        answer_text += f" ... 共{len(answers)}题"

    tags_text = "、".join(tags) if tags else "未选择"
    profile_text = ""
    if profile:
        parts = []
        if profile.get("location"):
            parts.append(f"城市: {profile['location']}")
        if profile.get("education"):
            parts.append(f"学历: {profile['education']}")
        if profile.get("job"):
            parts.append(f"职业: {profile['job']}")
        profile_text = "，".join(parts) if parts else "未填写"

    prompt = f"""请根据以下用户的心理问卷数据和个人信息，用3-5句话生成一份简短的人格画像摘要。

===== 用户数据 =====

问卷答题模式：{answer_text}
兴趣标签：{tags_text}
个人背景：{profile_text}

===== 输出要求 =====

用温暖而精准的语言描绘这个人的灵魂特质。
包含以下要素：
1. 一个四字核心标签（如"温润如玉的理想主义者"）
2. 性格亮点（2句话）
3. 情感特质（1句话）
4. 一句温暖的墨墨寄语，末尾加"——墨墨🐙"

全文控制在150字以内。禁止使用 markdown 格式。"""

    try:
        portrait_text = call_deepseek_sync(
            system_prompt=(
                "你是墨墨，一只可爱的小章鱼🐙。"
                "你擅长从心理问卷数据中洞察人的灵魂特质，"
                "用温暖、简洁、有诗意的语言描绘人格画像。"
                "你绝对不使用 markdown 格式。"
            ),
            user_prompt=prompt,
            temperature=0.7,
            max_tokens=500,
            timeout=30
        )

        # 保存到 soul_reports
        report = SoulReport.get_or_create(user.id, "peach_blossom")
        report.report_data = {
            "tags": tags,
            "profile": profile,
            "answer_count": len(answers)
        }
        report.ai_summary = portrait_text
        report.badge_label = "桃花"
        report.updated_at = datetime.utcnow()
        db.session.commit()

        return make_success_response({
            "portrait": portrait_text,
            "report": report.to_dict()
        })

    except ValueError as e:
        return make_error_response(str(e), error_code="SERVICE_UNAVAILABLE", status_code=503)
    except http_requests.exceptions.Timeout:
        return make_error_response("AI 响应超时", error_code="TIMEOUT", status_code=504)
    except http_requests.exceptions.RequestException as e:
        import logging as _logging
        _logging.getLogger(__name__).error(f"AI request error: {e}", exc_info=True)
        return make_error_response(
            "AI 服务暂时不可用",
            error_code="SERVICE_UNAVAILABLE",
            status_code=503
        )
    except Exception as e:
        db.session.rollback()
        import logging as _logging
        _logging.getLogger(__name__).error(f"Portrait generation failed: {e}", exc_info=True)
        return make_error_response(
            "生成画像失败，请稍后重试",
            error_code="INTERNAL_ERROR",
            status_code=500
        )
