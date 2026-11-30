"""
抽签/签到/墨币/运势 路由
从 metaphysics.py 拆分出来的独立路由模块
"""
from flask import Blueprint, request
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.services.checkin_service import CheckinService
import random
import json
import os
from datetime import datetime, date

fortune_bp = Blueprint("fortune", __name__, url_prefix="/api/metaphysics")

# 抽签数据缓存
_fortune_database = None


def load_fortune_database():
    """从 JSON 文件加载抽签数据"""
    global _fortune_database
    if _fortune_database is not None:
        return _fortune_database

    from flask import current_app
    data_path = os.path.join(current_app.root_path, 'data', 'fortune_data.json')

    try:
        with open(data_path, 'r', encoding='utf-8') as f:
            _fortune_database = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        # Fallback: 返回空数据
        _fortune_database = {}

    return _fortune_database


@fortune_bp.route("/ink-coins", methods=["GET"])
@require_auth
def get_ink_coins(user):
    """
    获取墨币余额和统计信息
    Requirements: 5.2, 2.9
    """
    from app.models.ink_coin import InkCoin
    from app.extensions import db

    ink_coin = InkCoin.query.filter_by(user_id=user.id).first()

    if not ink_coin:
        ink_coin = InkCoin(user_id=user.id, balance=0)
        db.session.add(ink_coin)
        db.session.commit()

    return make_success_response(data=ink_coin.to_dict())


@fortune_bp.route("/ink-coins/transactions", methods=["GET"])
@require_auth
def get_ink_coin_transactions(user):
    """
    获取墨币交易记录
    Requirements: 5.2
    """
    from app.models.ink_coin import InkCoin, InkCoinTransaction

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    per_page = min(per_page, 100)

    ink_coin = InkCoin.query.filter_by(user_id=user.id).first()

    if not ink_coin:
        return make_success_response(data={
            "transactions": [],
            "pagination": {
                "page": 1, "per_page": per_page,
                "total": 0, "pages": 0,
                "has_next": False, "has_prev": False
            }
        })

    pagination = InkCoinTransaction.query.filter_by(account_id=ink_coin.id)\
        .order_by(InkCoinTransaction.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    transactions = [t.to_dict() for t in pagination.items]

    return make_success_response(data={
        "transactions": transactions,
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
    })


@fortune_bp.route("/checkin-status", methods=["GET"])
@require_auth
def get_checkin_status(user):
    """获取签到状态"""
    status = CheckinService.get_checkin_status(user.id)
    return make_success_response(data=status)


@fortune_bp.route("/omikuji-draw", methods=["POST"])
@require_auth
def omikuji_draw(user):
    """
    抽签 - 每日签到抽签
    使用加权随机算法决定运势等级
    Requirements: 5.3, 2.4, 2.6, 2.7

    概率分布：
    - Level 1 锦鲤附体: 15% (50-68墨币，特殊: 168/188)
    - Level 2 吉星高照: 35% (28-38墨币)
    - Level 3 小确幸: 40% (15-25墨币)
    - Level 4 以静制动: 10% (6-12墨币)
    - Level 5 水逆退散: 5% (1-3墨币)
    """
    from app.models.fortune_record import FortuneRecord
    from app.extensions import db

    fortune_db = load_fortune_database()
    if not fortune_db:
        return make_error_response("抽签数据未就绪", error_code="DATA_NOT_FOUND", status_code=500)

    can_draw, reason = CheckinService.can_draw(user.id)
    if not can_draw:
        return make_error_response(reason, error_code="ALREADY_CHECKED_IN")

    state_keys = list(fortune_db.keys())
    weights = [15, 35, 40, 10, 5]

    total_weight = sum(weights)
    rand = random.random() * total_weight
    selected_key = state_keys[0]

    for i, key in enumerate(state_keys):
        rand -= weights[i]
        if rand <= 0:
            selected_key = key
            break

    state = fortune_db[selected_key]
    story_index = random.randint(0, len(state["stories"]) - 1)
    story = state["stories"][story_index]

    coin_ranges = {
        "super_luck": (50, 68),
        "good_luck": (28, 38),
        "small_luck": (15, 25),
        "calm_luck": (6, 12),
        "bad_luck": (1, 3)
    }

    min_coins, max_coins = coin_ranges.get(selected_key, (1, 10))
    coins = random.randint(min_coins, max_coins)

    if selected_key == "super_luck" and random.random() < 0.05:
        coins = random.choice([168, 188])

    is_admin = getattr(user, 'is_admin', False)

    CheckinService.save_draw_result(
        user_id=user.id,
        fortune_key=selected_key,
        story_index=story_index,
        coins=coins,
        title=state["title"],
        stars=state["stars"],
        icon=state["icon"],
        story_text=story["text"],
        yi=story["yi"],
        ji=story["ji"]
    )

    if not is_admin:
        fortune_record = FortuneRecord(
            user_id=user.id,
            fortune_date=date.today(),
            fortune_key=selected_key,
            story_index=story_index,
            title=state["title"],
            stars=state["stars"],
            icon=state["icon"],
            coins_earned=coins,
            story_text=story["text"],
            yi=story["yi"],
            ji=story["ji"]
        )
        db.session.add(fortune_record)

    db.session.commit()

    result = {
        "title": state["title"],
        "stars": state["stars"],
        "icon": state["icon"],
        "coins": coins,
        "story": story,
        "state_key": selected_key,
        "story_index": story_index,
        "date": date.today().isoformat(),
        "is_admin": is_admin
    }

    return make_success_response(data={"fortune": result})


@fortune_bp.route("/omikuji-claim", methods=["POST"])
@require_auth
def omikuji_claim(user):
    """
    领取签到奖励
    将待领取的墨币累加到用户余额
    Requirements: 5.4
    """
    from app.models.ink_coin import InkCoin
    from app.extensions import db

    is_admin = getattr(user, 'is_admin', False)

    success, claimed_coins, message = CheckinService.claim_reward(user.id)

    if not success:
        return make_error_response(message, error_code="CLAIM_FAILED")

    ink_coin = InkCoin.query.filter_by(user_id=user.id).first()
    if not ink_coin:
        ink_coin = InkCoin(user_id=user.id, balance=0)
        db.session.add(ink_coin)
        db.session.flush()

    ink_coin.add_coins(claimed_coins, "每日抽签奖励")
    db.session.commit()

    return make_success_response(
        data={
            "claimed_coins": claimed_coins,
            "total_coins": ink_coin.balance,
            "message": message,
            "is_admin": is_admin
        }
    )


@fortune_bp.route("/fortune-history", methods=["GET"])
@require_auth
def get_fortune_history(user):
    """
    获取抽签历史
    Requirements: 5.5, 2.5
    """
    from app.models.fortune_record import FortuneRecord

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 30, type=int)
    per_page = min(per_page, 100)

    pagination = FortuneRecord.get_user_history(user.id, page, per_page)
    records = [record.to_dict() for record in pagination.items]

    return make_success_response(data={
        "records": records,
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
    })


@fortune_bp.route("/daily-fortune", methods=["GET"])
def get_daily_fortune():
    """获取每日运势"""
    fortunes = [
        {
            "score": random.randint(60, 100),
            "keyword": random.choice(["大吉", "中吉", "小吉", "平", "小凶"]),
            "description": random.choice([
                "今日运势极佳，诸事顺利，宜把握机会。",
                "运势平稳，保持平常心即可。",
                "今日需谨慎行事，避免冲动决策。",
                "贵人相助，事半功倍。",
                "心想事成，万事如意。"
            ]),
            "yi": random.sample(["出行", "求财", "会友", "学习", "运动", "创作"], 3),
            "ji": random.sample(["争执", "熬夜", "暴饮暴食", "冲动消费", "拖延"], 2),
            "lucky_color": random.choice(["红色", "蓝色", "绿色", "黄色", "紫色"]),
            "lucky_number": random.randint(1, 9),
            "date": datetime.now().strftime("%Y-%m-%d")
        }
    ]

    return make_success_response(data={"fortune": fortunes[0]})
