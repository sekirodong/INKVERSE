"""
玄学工具路由（精简版）
MBTI、八字、塔罗(简版)、生命灵数、缘分匹配 等核心 API
注：抽签/签到/墨币已拆分到 fortune.py
注：塔罗会话管理已拆分到 tarot_session.py
注：灵魂卷轴已拆分到 soul_report.py
注：桃花潭已拆分到 peach_blossom.py
注：AI 代理(心镜/九宫/八字/MBTI)已拆分到 ai_routes.py
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.utils.ai_proxy import stream_deepseek_sse
import random
import os
import json
from datetime import datetime

metaphysics_bp = Blueprint("metaphysics", __name__, url_prefix="/api/metaphysics")


# ============================================================================
# 简版 MBTI / 八字 / 塔罗 / 灵数 / 匹配
# ============================================================================

@metaphysics_bp.route("/mbti", methods=["POST"])
@require_auth
def get_mbti(user):
    """MBTI人格分析（简化版）"""
    data = request.get_json() or {}
    birth_date = data.get("birth_date")

    if not birth_date:
        return make_error_response("缺少生日信息", error_code="MISSING_PARAMETER")

    mbti_types = ["INTJ", "INTP", "ENTJ", "ENTP", "INFJ", "INFP", "ENFJ", "ENFP",
                  "ISTJ", "ISFJ", "ESTJ", "ESFJ", "ISTP", "ISFP", "ESTP", "ESFP"]

    mbti_type = random.choice(mbti_types)

    descriptions = {
        "INTJ": "建筑师 - 富有想象力和战略性的思想家，一切皆在计划之中。",
        "INFJ": "提倡者 - 安静而神秘，鼓舞人心且不知疲倦的理想主义者。",
        "ENFP": "竞选者 - 热情、有创造力、社交能力强的自由精神。",
    }

    result = {
        "mbti_type": mbti_type,
        "description": descriptions.get(mbti_type, "独特的人格类型"),
        "traits": {
            "energy": random.choice(["内向(I)", "外向(E)"]),
            "information": random.choice(["实感(S)", "直觉(N)"]),
            "decision": random.choice(["思考(T)", "情感(F)"]),
            "lifestyle": random.choice(["判断(J)", "知觉(P)"])
        },
        "strengths": random.sample(["创造力", "分析能力", "同理心", "领导力", "适应力"], 3),
        "weaknesses": random.sample(["完美主义", "过度敏感", "固执", "缺乏耐心"], 2)
    }

    return make_success_response(data={"mbti": result})


@metaphysics_bp.route("/bazi", methods=["POST"])
@require_auth
def get_bazi(user):
    """八字命理分析（简化版）"""
    data = request.get_json() or {}
    birth_date = data.get("birth_date")
    birth_time = data.get("birth_time", "12:00")

    if not birth_date:
        return make_error_response("缺少生日信息", error_code="MISSING_PARAMETER")

    tian_gan = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    di_zhi = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    wu_xing = ["金", "木", "水", "火", "土"]

    result = {
        "year_pillar": f"{random.choice(tian_gan)}{random.choice(di_zhi)}",
        "month_pillar": f"{random.choice(tian_gan)}{random.choice(di_zhi)}",
        "day_pillar": f"{random.choice(tian_gan)}{random.choice(di_zhi)}",
        "hour_pillar": f"{random.choice(tian_gan)}{random.choice(di_zhi)}",
        "day_master": random.choice(tian_gan),
        "five_elements": {
            "金": random.randint(0, 3), "木": random.randint(0, 3),
            "水": random.randint(0, 3), "火": random.randint(0, 3),
            "土": random.randint(0, 3)
        },
        "analysis": "命主五行平衡，性格温和，适合从事创造性工作。",
        "lucky_element": random.choice(wu_xing),
        "career_advice": "适合从事文化、教育、艺术等领域。",
        "health_advice": "注意肝脏和心脏健康，保持规律作息。"
    }

    return make_success_response(data={"bazi": result})


@metaphysics_bp.route("/tarot", methods=["POST"])
@require_auth
def get_tarot(user):
    """塔罗占卜（简化版 - 三张牌阵）"""
    data = request.get_json() or {}
    question = data.get("question")

    if not question:
        return make_error_response("请输入您的问题", error_code="MISSING_PARAMETER")

    # VIP 权限检查（此端点现在调用 DeepSeek API，需要限制）
    from app.models.payment import Membership
    membership = Membership.query.filter_by(user_id=user.id).first()
    if not membership or not membership.is_active():
        return make_error_response(
            "塔罗占卜为 VIP 专属功能，请先开通会员",
            error_code="VIP_REQUIRED",
            status_code=403
        )

    from flask import current_app
    from app.services.tarot_element_engine import generate_full_analysis
    from app.services.tarot_prompts import build_tarot_analysis_prompt, TAROT_MASTER_SYSTEM_PROMPT
    from app.utils.ai_proxy import call_deepseek_messages_sync

    data_path = os.path.join(current_app.root_path, 'data', 'tarot_cards_enhanced.json')
    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            all_cards = json.load(f)
    except FileNotFoundError:
        return make_error_response("塔罗牌数据文件不存在", error_code="DATA_NOT_FOUND", status_code=500)

    # 抽取3张大阿卡纳
    available_cards = [c for c in all_cards if c.get("arcana") == "major"]
    cards = [{**c} for c in random.sample(available_cards, 3)]  # 浅拷贝，避免污染原始数据
    
    for c in cards:
        c["is_reversed"] = random.random() < 0.3

    positions = ["过去", "现在", "未来"]
    
    # 元素计算
    element_analysis = generate_full_analysis(cards, positions)
    
    # 生成prompt
    prompt = build_tarot_analysis_prompt(
        question=question,
        cards=cards,
        spread_type="three_card",
        spread_positions=positions,
        element_analysis=element_analysis
    )

    try:
        messages = [
            {"role": "system", "content": TAROT_MASTER_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]
        interpretation = call_deepseek_messages_sync(messages, max_tokens=2000, temperature=0.82)
    except Exception as e:
        interpretation = f"星象能量波动，暂时无法解读：{str(e)}"

    result = {
        "question": question,
        "spread": "三张牌阵",
        "cards": [
            {"position": positions[0], **cards[0]},
            {"position": positions[1], **cards[1]},
            {"position": positions[2], **cards[2]}
        ],
        "element_analysis": element_analysis,
        "interpretation": interpretation
    }

    return make_success_response(data={"tarot": result})


@metaphysics_bp.route("/nine-numbers", methods=["POST"])
@require_auth
def get_nine_numbers(user):
    """生命灵数分析"""
    data = request.get_json() or {}
    birth_date = data.get("birth_date")

    if not birth_date:
        return make_error_response("缺少生日信息", error_code="MISSING_PARAMETER")

    try:
        date_obj = datetime.strptime(birth_date, "%Y-%m-%d")
        digits = [int(d) for d in birth_date.replace("-", "")]

        total = sum(digits)
        while total > 9:
            total = sum(int(d) for d in str(total))

        life_number = total

        descriptions = {
            1: "领导者 - 独立、创新、有开拓精神",
            2: "和平使者 - 敏感、合作、善于调解",
            3: "创造者 - 表达力强、乐观、有艺术天赋",
            4: "建设者 - 务实、稳定、有组织能力",
            5: "自由者 - 冒险、多变、追求自由",
            6: "关怀者 - 负责、和谐、重视家庭",
            7: "思考者 - 分析、内省、追求真理",
            8: "成就者 - 权力、物质、追求成功",
            9: "完成者 - 博爱、理想、追求完美"
        }

        result = {
            "life_number": life_number,
            "description": descriptions.get(life_number, "独特的生命数字"),
            "personality": f"生命灵数{life_number}的人具有独特的个性特质。",
            "career": "适合从事需要创造力和独立思考的工作。",
            "relationship": "在感情中需要平衡独立与亲密的关系。",
            "lucky_years": [life_number + i * 9 for i in range(1, 6)]
        }

        return make_success_response(data={"nine_numbers": result})

    except ValueError:
        return make_error_response("日期格式错误，请使用YYYY-MM-DD格式", error_code="INVALID_PARAMETER")


@metaphysics_bp.route("/matching", methods=["POST"])
@require_auth
def get_matching(user):
    """缘分匹配分析"""
    data = request.get_json() or {}
    user_id_1 = data.get("user_id_1")
    user_id_2 = data.get("user_id_2")

    if not user_id_1 or not user_id_2:
        return make_error_response("缺少用户信息", error_code="MISSING_PARAMETER")

    score = random.randint(60, 99)

    reasons = [
        "你们的性格互补，能够相互理解和支持。",
        "你们有相似的价值观和人生目标。",
        "你们的五行相生，命理相合。",
        "你们的生命灵数和谐共振。",
        "你们的星座配对度很高。"
    ]

    result = {
        "score": score,
        "level": "极佳" if score >= 90 else "很好" if score >= 80 else "良好" if score >= 70 else "一般",
        "reason": random.choice(reasons),
        "thread_strength": score,
        "compatibility": {
            "personality": random.randint(70, 100),
            "values": random.randint(70, 100),
            "lifestyle": random.randint(70, 100),
            "communication": random.randint(70, 100)
        },
        "advice": "建议多沟通交流，增进相互了解。保持开放的心态，尊重彼此的差异。"
    }

    return make_success_response(data={"matching": result})


# ============================================================================
# MBTI System APIs
# ============================================================================

@metaphysics_bp.route("/mbti/questions", methods=["GET"])
def get_mbti_questions():
    """获取MBTI题目（96道题）"""
    import json
    import os
    from flask import current_app

    data_path = os.path.join(current_app.root_path, 'data', 'mbti_questions.json')

    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            mbti_data = json.load(f)
    except FileNotFoundError:
        return make_error_response("MBTI题目数据文件不存在", error_code="DATA_NOT_FOUND", status_code=500)
    except json.JSONDecodeError:
        return make_error_response("MBTI题目数据格式错误", error_code="DATA_FORMAT_ERROR", status_code=500)

    questions = []
    dimensions_info = {}

    for dim_key, dim_data in mbti_data.items():
        dimensions_info[dim_key] = {
            "dimension": dim_data["dimension"],
            "description": dim_data["description"]
        }
        for question in dim_data["questions"]:
            questions.append({
                "id": question["id"],
                "dimension": dim_key,
                "question": question["question"],
                "option_a": question["option_a"],
                "option_b": question["option_b"]
            })

    questions.sort(key=lambda x: x["id"])

    return make_success_response(data={
        "questions": questions,
        "dimensions": dimensions_info
    })


@metaphysics_bp.route("/mbti/submit", methods=["POST"])
@require_auth
def submit_mbti(user):
    """提交MBTI测试答案"""
    from app.services.mbti_service import MBTIService
    from app.models.mbti_result import MBTIResult
    from app.extensions import db

    data = request.get_json() or {}
    answers = data.get("answers")

    if not answers:
        return make_error_response("缺少答案数据", error_code="MISSING_PARAMETER")

    if len(answers) != 96:
        return make_error_response(
            f"答案不完整，需要96道题的答案，当前只有{len(answers)}道",
            error_code="INVALID_MBTI_ANSWERS"
        )

    for qid, answer in answers.items():
        try:
            question_id = int(qid)
            if question_id < 1 or question_id > 96:
                return make_error_response(
                    f"题目ID {qid} 超出范围（1-96）",
                    error_code="INVALID_MBTI_ANSWERS"
                )
            if answer not in ['A', 'B']:
                return make_error_response(
                    f"题目 {qid} 的答案 '{answer}' 无效，必须是 'A' 或 'B'",
                    error_code="INVALID_MBTI_ANSWERS"
                )
        except ValueError:
            return make_error_response(
                f"题目ID '{qid}' 格式错误",
                error_code="INVALID_MBTI_ANSWERS"
            )

    try:
        result = MBTIService.calculate_mbti_result(answers)

        mbti_result = MBTIResult(
            user_id=user.id,
            personality_type=result["personality_type"],
            ei_score=result["dimensions"]["EI"]["score"],
            sn_score=result["dimensions"]["SN"]["score"],
            tf_score=result["dimensions"]["TF"]["score"],
            jp_score=result["dimensions"]["JP"]["score"],
            ei_percentage=result["dimensions"]["EI"]["percentage"],
            sn_percentage=result["dimensions"]["SN"]["percentage"],
            tf_percentage=result["dimensions"]["TF"]["percentage"],
            jp_percentage=result["dimensions"]["JP"]["percentage"],
            answers=answers
        )

        db.session.add(mbti_result)
        db.session.commit()

        detailed_desc = MBTIService.get_detailed_description(result["personality_type"])
        if detailed_desc:
            result["detailed_description"] = detailed_desc

        return make_success_response(data=result)

    except ValueError as e:
        return make_error_response(str(e), error_code="INVALID_MBTI_ANSWERS")
    except Exception as e:
        db.session.rollback()
        return make_error_response(
            "保存MBTI结果时发生错误",
            error_code="INTERNAL_ERROR",
            status_code=500
        )


@metaphysics_bp.route("/mbti/result", methods=["GET"])
@require_auth
def get_mbti_result(user):
    """获取MBTI测试结果"""
    from app.models.mbti_result import MBTIResult
    from app.services.mbti_service import MBTIService

    mbti_result = MBTIResult.get_latest_result(user.id)

    if not mbti_result:
        return make_error_response(
            "您还没有进行MBTI测试",
            error_code="NO_MBTI_RESULT",
            status_code=404
        )

    result_dict = mbti_result.to_dict()

    result_dict["description"] = MBTIService.TYPE_DESCRIPTIONS.get(
        mbti_result.personality_type,
        "独特的性格类型"
    )
    result_dict["analysis"] = MBTIService.get_dimension_analysis(result_dict["dimensions"])

    detailed_desc = MBTIService.get_detailed_description(mbti_result.personality_type)
    if detailed_desc:
        result_dict["detailed_description"] = detailed_desc

    return make_success_response(data=result_dict)


@metaphysics_bp.route("/mbti/description/<personality_type>", methods=["GET"])
def get_mbti_description(personality_type: str):
    """获取MBTI性格类型的详细描述"""
    from app.services.mbti_service import MBTIService

    personality_type = personality_type.upper()
    if len(personality_type) != 4 or not all(c in 'EISTFNJP' for c in personality_type):
        return make_error_response(
            "无效的MBTI性格类型",
            error_code="INVALID_PERSONALITY_TYPE"
        )

    detailed_desc = MBTIService.get_detailed_description(personality_type)

    if not detailed_desc:
        return make_error_response(
            f"未找到{personality_type}的详细描述",
            error_code="DESCRIPTION_NOT_FOUND"
        )

    detailed_desc["personality_type"] = personality_type

    return make_success_response(data=detailed_desc)


# ============================================================================
# AI Interpretation Endpoints (using shared ai_proxy utility)
# ============================================================================

@metaphysics_bp.route("/nine-numbers/ai-summary", methods=["POST"])
@require_auth
def nine_numbers_ai_summary(user):
    """生命灵数 AI 个性化建议（流式输出）— 六段增强版"""
    data = request.get_json() or {}

    life_path = data.get("life_path_number")
    if not life_path or life_path < 1 or life_path > 9:
        return make_error_response("生命路径数字无效", error_code="INVALID_PARAMETER")

    core_title = data.get("core_title", "")
    personality_highlight = data.get("personality_highlight", "")
    personality_shadow = data.get("personality_shadow", "")
    career_advice = data.get("career_advice", "")
    love_insight = data.get("love_insight", "")
    element_info = data.get("element_info", {})
    active_arrows = data.get("active_arrows", [])
    emotional_warnings = data.get("emotional_warnings", [])
    grid_summary = data.get("grid_analysis_summary", "")
    is_master = data.get("is_master_number", False)
    master_num = data.get("master_number")

    # Phase 2: new fields
    pinnacle_info = data.get("pinnacle_info", "")
    karmic_debts = data.get("karmic_debts", [])
    weakness_arrows = data.get("weakness_arrows", [])
    health_hints = data.get("health_hints", "")

    master_text = ""
    if is_master and master_num:
        master_text = f"\n特殊提示：此人的原始计算数字为 {master_num}，这是一个大师数字，代表着更高的灵魂使命和特殊性。"

    element_text = ""
    if element_info:
        element_text = f"五行属性：{element_info.get('element', '')}，星名：{element_info.get('star_name', '')}，DISC类型：{element_info.get('disc', '')}"

    arrows_text = "、".join(active_arrows) if active_arrows else "无特殊天赋线"
    warnings_text = "、".join(emotional_warnings) if emotional_warnings else "无特殊预警"

    # Phase 2: new data sections
    pinnacle_text = f"\n当前大运阶段：{pinnacle_info}" if pinnacle_info else ""
    karmic_text = ""
    if karmic_debts:
        karmic_text = "\n业力债务数：" + "；".join(karmic_debts)
    weakness_text = ""
    if weakness_arrows:
        weakness_text = "\n空缺预警线：" + "；".join(weakness_arrows)
    health_text = f"\n五行健康提示：{health_hints}" if health_hints else ""

    prompt = f"""请为这位用户写一份专属的命理总结报告。

===== 用户数据 =====

生命路径数字：{life_path}号人（{core_title}）
{master_text}
{element_text}

性格光芒：{personality_highlight}

性格阴影：{personality_shadow}

职业方向：{career_advice}

爱情洞察：{love_insight}

激活的天赋线：{arrows_text}

能量预警：{warnings_text}

九宫格能量分布：{grid_summary}
{pinnacle_text}
{karmic_text}
{weakness_text}
{health_text}

===== 输出要求 =====

请严格按照以下六个段落输出，每段用 emoji 开头，段落之间空一行。全文约600字。

第一段，用 🔮 开头：灵魂解读。结合此人的生命路径数字、五行属性和九宫格分布，用3-4句话精准描述这个人的核心特质和灵魂底色。

第二段，用 🌱 开头：成长方向。根据此人的"性格阴影"和业力债务数（如有），给出2-3条具体可执行的成长建议。如果有业力课题，要点明这是此生需要修炼的灵魂功课。

第三段，用 🏥 开头：身心平衡。根据五行健康映射和空缺预警线（如有），给出身体和心理层面的注意事项和日常调养建议。如果无健康数据，则根据此人数字特质给出生活方式建议。

第四段，用 ⏳ 开头：运势走向。根据当前大运阶段信息（如有），解读此人当下所处的人生阶段和能量状态，给出战略性的方向建议。如果无大运数据，则给出基于当前年份的通用运势提示。

第五段，用 🌙 开头：近期提示。根据此人的能量分布和预警信息，给出近期最需要注意的事项和实用建议。

第六段，用 💫 开头：墨墨寄语。写一句直击灵魂的个性化祝福，末尾加上"——墨墨🐙"。

===== 格式禁令 =====

禁止使用星号（*）、井号（#）、加粗、斜体等任何 markdown 格式。
禁止使用编号列表（1. 2. 3.），如需分点请用 emoji 符号分隔。
语气要像一个温暖又有点俏皮的好朋友在和你聊天。"""

    return stream_deepseek_sse(
        system_prompt="你是墨墨，一只可爱的小章鱼🐙。你是用户的专属命理分析师和知心朋友。你说话温暖、俏皮，偶尔卖萌，但分析非常专业精准。你绝对不使用 markdown 格式，只用 emoji 和自然的中文表达。",
        user_prompt=prompt,
        temperature=0.7,
        max_tokens=2000,
        timeout=90
    )


@metaphysics_bp.route("/bazi/ai-interpretation", methods=["POST"])
@require_auth
def bazi_ai_interpretation(user):
    """八字排盘 AI 五维度解读（流式输出）"""
    import datetime as dt

    data = request.get_json() or {}

    nickname = data.get("nickname", "你")
    gender = "女性" if data.get("gender") == "yin" else "男性"
    pillars = data.get("pillars", [])
    day_master = data.get("dayMaster", "")
    day_master_wx = data.get("dayMasterWuXing", "")
    day_master_yy = data.get("dayMasterYinYang", "")
    wx_stats = data.get("wuXingStats", {})
    da_yun_list = data.get("daYunList", [])
    qi_yun_age = data.get("qiYunAge", 0)
    tai_yuan = data.get("taiYuan", "")
    ming_gong = data.get("mingGong", "")
    xi_shen = data.get("xiShen", "")
    xing_zuo = data.get("xingZuo", "")
    sheng_xiao = data.get("shengXiao", "")
    solar_date = data.get("solarDate", "")
    lunar_date = data.get("lunarDate", "")

    if not pillars or len(pillars) < 4:
        return make_error_response("八字数据不完整", error_code="INVALID_PARAMETER")

    pillar_texts = []
    for p in pillars:
        pillar_texts.append(
            f"{p.get('name', '')}：天干{p.get('tianGan', '')}（{p.get('wuXing', '')}）"
            f" 地支{p.get('diZhi', '')} 十神{p.get('shiShenGan', '')} "
            f"藏干{p.get('hideGan', '')} 纳音{p.get('naYin', '')} 地势{p.get('diShi', '')}"
        )
    pillars_str = "\n".join(pillar_texts)

    total = wx_stats.get("total", 1) or 1
    wx_detail = (
        f"金{wx_stats.get('jin', 0)} 木{wx_stats.get('mu', 0)} "
        f"水{wx_stats.get('shui', 0)} 火{wx_stats.get('huo', 0)} 土{wx_stats.get('tu', 0)} "
        f"（共{total}个）"
    )

    wx_map = {
        "金": wx_stats.get("jin", 0), "木": wx_stats.get("mu", 0),
        "水": wx_stats.get("shui", 0), "火": wx_stats.get("huo", 0),
        "土": wx_stats.get("tu", 0)
    }
    strongest_wx = max(wx_map, key=wx_map.get)
    weakest_wx = min(wx_map, key=wx_map.get)

    current_year = dt.datetime.now().year
    current_dayun = None
    future_dayuns = []
    for dy in da_yun_list:
        start_year = dy.get("startYear", 0)
        end_year = dy.get("endYear", 9999)
        if start_year <= current_year <= end_year:
            current_dayun = dy
        elif start_year > current_year and len(future_dayuns) < 2:
            future_dayuns.append(dy)

    dayun_str = ""
    if current_dayun:
        dayun_str += (
            f"当前大运：{current_dayun.get('ganZhi', '')} "
            f"（{current_dayun.get('startAge', '')}~{current_dayun.get('endAge', '')}岁，"
            f"{current_dayun.get('startYear', '')}~{current_dayun.get('endYear', '')}年）\n"
        )
    if future_dayuns:
        for fdy in future_dayuns:
            dayun_str += (
                f"即将大运：{fdy.get('ganZhi', '')} "
                f"（{fdy.get('startAge', '')}~{fdy.get('endAge', '')}岁，"
                f"{fdy.get('startYear', '')}~{fdy.get('endYear', '')}年）\n"
            )

    if not dayun_str:
        dayun_str = "大运数据暂未获取"

    prompt = f"""你是一位精通中国传统命理学的现代AI命理师。
请为以下用户出具一份专业的八字解读报告。

===== 用户八字数据 =====

姓名/昵称：{nickname}
性别：{gender}
公历生日：{solar_date}
农历：{lunar_date}
星座：{xing_zuo}  生肖：{sheng_xiao}年

四柱干支：
{pillars_str}

日主：{day_master}（{day_master_yy}{day_master_wx}）
胎元：{tai_yuan}  命宫：{ming_gong}  喜神方位：{xi_shen}

五行能量分布：{wx_detail}
最旺五行：{strongest_wx}  最弱五行：{weakest_wx}

大运信息：
{dayun_str}

起运年龄：{qi_yun_age}岁

===== 输出要求 =====

请严格按照五个维度依次输出，每个维度用【维度标题】开头。每个维度约250-350字。
全文禁止使用 markdown 格式。语气专业但温暖。

【维度一：核心性格与内在驱动】
【维度二：天赋优势与社会价值】
【维度三：能量流转与生命周期】
【维度四：人际羁绊与情感关系】
【维度五：五行旺衰与身心平衡】"""

    return stream_deepseek_sse(
        system_prompt=(
            "你是一位融贯古今的命理大师，精通子平八字、十神论命、大运流年推演，"
            "同时深谙荣格心理学、MBTI性格分析、积极心理学和现代生活方式咨询。"
            "你从不使用晦涩的命理术语，也不使用任何 markdown 格式，"
            "只用清晰优美的中文和恰到好处的 emoji 表达。"
        ),
        user_prompt=prompt,
        temperature=0.72,
        max_tokens=4000,
        timeout=120
    )


@metaphysics_bp.route("/mbti/ai-interpretation", methods=["POST"])
@require_auth
def mbti_ai_interpretation(user):
    """MBTI 性格 AI 五维度深度解读（流式输出）"""
    data = request.get_json() or {}

    personality_type = data.get("personality_type", "")
    title = data.get("title", "")
    badge = data.get("badge", "")
    description = data.get("description", "")
    tags = data.get("tags", [])
    stats = data.get("stats", {})

    if not personality_type or len(personality_type) != 4:
        return make_error_response("MBTI 类型无效", error_code="INVALID_PARAMETER")

    e_pct = stats.get("E", 50)
    i_pct = stats.get("I", 50)
    s_pct = stats.get("S", 50)
    n_pct = stats.get("N", 50)
    t_pct = stats.get("T", 50)
    f_pct = stats.get("F", 50)
    j_pct = stats.get("J", 50)
    p_pct = stats.get("P", 50)

    tags_text = "、".join(tags) if tags else "无"

    cognitive_functions = {
        "INTJ": "Ni-Te-Fi-Se", "INTP": "Ti-Ne-Si-Fe", "ENTJ": "Te-Ni-Se-Fi", "ENTP": "Ne-Ti-Fe-Si",
        "INFJ": "Ni-Fe-Ti-Se", "INFP": "Fi-Ne-Si-Te", "ENFJ": "Fe-Ni-Se-Ti", "ENFP": "Ne-Fi-Te-Si",
        "ISTJ": "Si-Te-Fi-Ne", "ISFJ": "Si-Fe-Ti-Ne", "ESTJ": "Te-Si-Ne-Fi", "ESFJ": "Fe-Si-Ne-Ti",
        "ISTP": "Ti-Se-Ni-Fe", "ISFP": "Fi-Se-Ni-Te", "ESTP": "Se-Ti-Fe-Ni", "ESFP": "Se-Fi-Te-Ni"
    }
    func_stack = cognitive_functions.get(personality_type, "未知")

    dims = [
        ("E/I", abs(e_pct - i_pct), f"{'E' if e_pct > i_pct else 'I'} {max(e_pct, i_pct)}%"),
        ("S/N", abs(s_pct - n_pct), f"{'S' if s_pct > n_pct else 'N'} {max(s_pct, n_pct)}%"),
        ("T/F", abs(t_pct - f_pct), f"{'T' if t_pct > f_pct else 'F'} {max(t_pct, f_pct)}%"),
        ("J/P", abs(j_pct - p_pct), f"{'J' if j_pct > p_pct else 'P'} {max(j_pct, p_pct)}%"),
    ]
    dims.sort(key=lambda x: x[1], reverse=True)
    strongest_dim = dims[0][2]

    prompt = f"""请为以下 MBTI 测试结果出具一份精炼、深度、个性化的性格解读报告。

性格类型：{personality_type}（{title}）
标签：{badge}
关键词：{tags_text}
认知功能栈：{func_stack}

四维度精确数值：
  E {e_pct}% vs I {i_pct}%
  S {s_pct}% vs N {n_pct}%
  T {t_pct}% vs F {f_pct}%
  J {j_pct}% vs P {p_pct}%

最显著倾向：{strongest_dim}

请严格按以下五个维度依次输出，每个维度用【维度标题】开头。每个维度约200-250字。

【维度一：灵魂底色与核心驱动】
【维度二：天赋优势与职场密码】
【维度三：情感世界与人际关系】
【维度四：能量管理与身心平衡】
【维度五：墨墨寄语】"""

    return stream_deepseek_sse(
        system_prompt=(
            "你是一位融贯东西方智慧的灵魂分析师，精通荣格心理学、MBTI 认知功能理论。"
            "你的分析有深度、有洞见、有温度。"
            "你从不使用任何 markdown 格式，只用清晰优美的中文和恰到好处的 emoji 表达。"
            "你的输出必须精炼紧凑。"
        ),
        user_prompt=prompt,
        temperature=0.72,
        max_tokens=4096,
        timeout=120
    )
