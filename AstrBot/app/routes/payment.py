"""
支付路由
处理墨币充值、会员订阅和虎皮椒回调
"""
import hashlib
import hmac
import logging
import requests
from datetime import datetime, timedelta
from flask import Blueprint, request, current_app
from app.utils.response import make_success_response, make_error_response
from app.utils.decorators import require_auth
from app.extensions import db

logger = logging.getLogger(__name__)

payment_bp = Blueprint("payment", __name__, url_prefix="/api/payment")

# ============================================================================
# 定价配置 - 来自《墨见浮生定价策略设计》
# ============================================================================

# 充值阶梯: 1 RMB = 10 墨币
RECHARGE_TIERS = {
    "tier_6": {
        "name": "初探",
        "amount_rmb": 6,
        "coins": 60,
        "bonus": 0,
        "tag": None,
        "description": "适合初次体验",
    },
    "tier_28": {
        "name": "进阶",
        "amount_rmb": 28,
        "coins": 280,
        "bonus": 30,
        "tag": None,
        "description": "日常轻度使用",
    },
    "tier_88": {
        "name": "墨韵",
        "amount_rmb": 88,
        "coins": 880,
        "bonus": 100,
        "tag": "最受欢迎",
        "description": "深度探索推荐",
    },
    "tier_298": {
        "name": "鸿儒",
        "amount_rmb": 298,
        "coins": 2980,
        "bonus": 520,
        "tag": "极致尊享",
        "description": "全景沉浸式体验",
    },
}

# 会员套餐
MEMBERSHIP_PLANS = {
    "monthly": {
        "name": "墨灵月契",
        "amount_rmb": 28,
        "duration_days": 30,
        "plan_type": "monthly",
        "is_first": False,
        "description": "单月买断",
        "per_month": 28,
    },
    "quarterly": {
        "name": "墨灵季契",
        "amount_rmb": 68,
        "duration_days": 90,
        "plan_type": "quarterly",
        "is_first": False,
        "description": "季度会员 · 折合 ¥22.6/月",
        "per_month": 22.6,
    },
    "yearly": {
        "name": "墨灵年契",
        "amount_rmb": 228,
        "duration_days": 365,
        "plan_type": "yearly",
        "is_first": False,
        "description": "年度会员 · 折合 ¥19/月",
        "tag": "🔥性价比之王",
        "per_month": 19,
        "per_day": 0.62,
    },
}

# 功能定价 (墨币) — 对齐 pricing_config.py 真实价格
FEATURE_PRICES = {
    "bazi_detail": {"name": "八字排盘 AI 详批", "coins": 480, "emoji": "📜"},
    "mbti_deep": {"name": "MBTI 深度解析档案", "coins": 99, "emoji": "🧠"},
    "tarot_single": {"name": "AETHERIA 塔罗·单牌指引", "coins": 80, "emoji": "🃏"},
    "tarot_inquiry": {"name": "AETHERIA 塔罗·专项问答", "coins": 80, "emoji": "🔮"},
    "tarot_spread": {"name": "AETHERIA 塔罗·复杂牌阵", "coins": 180, "emoji": "🔮"},
    "nine_numbers": {"name": "灵宫九数解析", "coins": 299, "emoji": "🔢"},
    "peach_connect": {"name": "桃花潭深度连接", "coins": 50, "emoji": "🌸"},
    "tarot_daily": {"name": "每日指引", "coins": 0, "emoji": "☀️"},
}

# 会员特权列表
MEMBERSHIP_PRIVILEGES = [
    {"icon": "🎁", "title": "每月赠送 600 墨币", "desc": "激活会员即刻到账，次月自动续发，长期稳定积累"},
    {"icon": "✨", "title": "全站 AI 功能八折", "desc": "八字、塔罗、MBTI、九数等所有付费功能均享 8 折优惠"},
    {"icon": "🔮", "title": "心镜模式专属", "desc": "解锁 VIP 独享的灵魂探讨深度对话功能"},
    {"icon": "💎", "title": "尊享身份标识", "desc": "专属会员徽章，社交界面金色昵称"},
]


# ============================================================================
# 虎皮椒签名工具
# ============================================================================

def get_xunhu_credentials(payment_type: str) -> tuple:
    """
    根据支付通道选择对应的虎皮椒凭证（appid, key）
    - wechat → XUNHU_PAY_WECHAT_*
    - alipay → XUNHU_PAY_ALIPAY_*
    - 其它   → 旧 XUNHU_PAY_APPID/KEY 回退
    """
    pt = (payment_type or "wechat").lower()
    if pt == "wechat":
        appid = current_app.config.get("XUNHU_PAY_WECHAT_APPID", "")
        key = current_app.config.get("XUNHU_PAY_WECHAT_KEY", "")
    elif pt == "alipay":
        appid = current_app.config.get("XUNHU_PAY_ALIPAY_APPID", "")
        key = current_app.config.get("XUNHU_PAY_ALIPAY_KEY", "")
    else:
        appid, key = "", ""

    # 回退到旧默认值（保持兼容）
    if not appid:
        appid = current_app.config.get("XUNHU_PAY_APPID", "")
    if not key:
        key = current_app.config.get("XUNHU_PAY_KEY", "")
    return appid, key


def xunhu_sign(params: dict, api_key: str) -> str:
    """
    虎皮椒签名算法 (v1.1):
    1. 参数按 key ASCII 字典序排序
    2. 过滤空值和 hash 字段
    3. 拼接为 key=value&key=value...
    4. 末尾直接追加 appsecret (不加 &key=)
    5. MD5 取 32 位小写
    官方文档: stringSignTemp = stringA + appsecret
    """
    sorted_params = sorted(
        [(k, v) for k, v in params.items() if v is not None and v != '' and k != 'hash'],
        key=lambda x: x[0]
    )
    sign_str = '&'.join(f'{k}={v}' for k, v in sorted_params)
    sign_str += api_key  # ← 直接拼接，不加 &key=
    return hashlib.md5(sign_str.encode('utf-8')).hexdigest()


# ============================================================================
# API 端点
# ============================================================================

@payment_bp.route("/recharge-plans", methods=["GET"])
@require_auth
def get_recharge_plans(user):
    """获取充值阶梯 + 会员套餐 + 功能定价"""
    from app.models.payment import Membership

    membership = Membership.query.filter_by(user_id=user.id).first()

    # 直接返回所有套餐（monthly_first 已移除）
    plans = dict(MEMBERSHIP_PLANS)

    return make_success_response(data={
        "recharge_tiers": RECHARGE_TIERS,
        "membership_plans": plans,
        "feature_prices": FEATURE_PRICES,
        "membership_privileges": MEMBERSHIP_PRIVILEGES,
        "membership_status": membership.to_dict() if membership else None,
    })


@payment_bp.route("/create-order", methods=["POST"])
@require_auth
def create_order(user):
    """
    创建支付订单并调用虎皮椒获取支付链接

    请求体:
    {
        "plan_key": "tier_88" | "monthly" | "monthly_first" | "yearly",
        "payment_type": "wechat"  (可选，默认微信)
    }
    """
    from app.models.payment import PaymentOrder, Membership

    data = request.get_json() or {}
    plan_key = data.get("plan_key")
    payment_type = (data.get("payment_type") or "wechat").lower()

    if not plan_key:
        return make_error_response("缺少套餐标识", error_code="MISSING_PARAMETER")

    if payment_type not in ("wechat", "alipay"):
        return make_error_response(
            "不支持的支付方式，请选择微信或支付宝",
            error_code="INVALID_PAYMENT_TYPE"
        )

    # 确定订单类型和金额
    if plan_key in RECHARGE_TIERS:
        tier = RECHARGE_TIERS[plan_key]
        order_type = "recharge"
        amount_rmb = tier["amount_rmb"]
        coins_amount = tier["coins"]
        bonus_coins = tier["bonus"]
        title = f"墨见浮生 · {tier['name']}充值包"
    elif plan_key in MEMBERSHIP_PLANS:
        plan = MEMBERSHIP_PLANS[plan_key]
        order_type = "membership"
        amount_rmb = plan["amount_rmb"]
        coins_amount = 0
        bonus_coins = 0
        title = f"墨见浮生 · {plan['name']}"

        # 检查首月破冰价资格：is_first_month=True 表示该用户已使用过该优惠
        if plan_key == "monthly_first":
            membership = Membership.query.filter_by(user_id=user.id).first()
            if membership and membership.is_first_month:
                return make_error_response("您已使用过首月破冰价优惠", error_code="FIRST_MONTH_USED")
    else:
        return make_error_response("无效的套餐标识", error_code="INVALID_PLAN")

    # 创建订单
    order = PaymentOrder(
        order_no=PaymentOrder.generate_order_no(),
        user_id=user.id,
        order_type=order_type,
        amount_fen=int(amount_rmb * 100),
        coins_amount=coins_amount,
        bonus_coins=bonus_coins,
        plan_key=plan_key,
        status='pending',
    )
    db.session.add(order)
    db.session.commit()

    # 调用虎皮椒支付网关；按 payment_type 选择对应通道凭证
    gateway = current_app.config.get('XUNHU_PAY_GATEWAY', '')
    appid, api_key = get_xunhu_credentials(payment_type)
    notify_url = current_app.config.get('XUNHU_PAY_NOTIFY_URL', '')
    return_url = current_app.config.get('XUNHU_PAY_RETURN_URL', '')

    if not gateway or not api_key or not appid:
        # 未配置对应通道的支付凭证
        logger.warning(
            f"支付通道 {payment_type} 缺少配置：gateway={bool(gateway)}, "
            f"appid={bool(appid)}, key={bool(api_key)}"
        )
        return make_success_response(data={
            "order": order.to_dict(),
            "pay_url": None,
            "message": f"{ '微信' if payment_type == 'wechat' else '支付宝' }支付通道未配置，请联系管理员",
        })

    logger.info(f"创建支付订单: order_no={order.order_no}, channel={payment_type}, appid={appid}, amount=¥{amount_rmb}")

    # 虎皮椒请求参数
    pay_params = {
        "version": "1.1",
        "appid": appid,
        "trade_order_id": order.order_no,
        "total_fee": str(amount_rmb),
        "title": title,
        "time": str(int(datetime.utcnow().timestamp())),
        "notify_url": notify_url,
        "return_url": return_url,
        "nonce_str": order.order_no[-8:],
        "type": payment_type,
    }

    # 签名
    pay_params["hash"] = xunhu_sign(pay_params, api_key)

    try:
        resp = requests.post(gateway, data=pay_params, timeout=15)
        result = resp.json()

        if result.get("errcode") == 0:
            # 支付宝优先使用 H5 跳转 URL，微信优先使用扫码地址
            if payment_type == 'alipay':
                pay_url = result.get("url") or result.get("url_qrcode")
            else:
                pay_url = result.get("url_qrcode") or result.get("url")
            return make_success_response(data={
                "order": order.to_dict(),
                "pay_url": pay_url,
                "payment_type": payment_type,
            })
        else:
            logger.error(f"虎皮椒支付创建失败: {result}")
            return make_error_response(
                f"支付创建失败: {result.get('errmsg', '未知错误')}",
                error_code="PAYMENT_GATEWAY_ERROR",
                status_code=502,
            )
    except Exception as e:
        logger.error(f"虎皮椒网关请求异常: {e}")
        return make_error_response(
            "支付网关请求失败，请稍后重试",
            error_code="PAYMENT_GATEWAY_ERROR",
            status_code=502,
        )


@payment_bp.route("/notify", methods=["POST"])
def payment_notify():
    """
    虎皮椒异步回调
    验签 → 校验金额/订单 → 行锁更新订单 → 充值墨币或开通会员（同一事务保证幂等）
    """
    from app.models.payment import PaymentOrder, Membership
    from app.models.ink_coin import InkCoin

    # 获取回调参数
    params = request.form.to_dict()
    callback_hash = params.get("hash", "")
    callback_appid = params.get("appid", "")

    # 根据回调的 appid 选择对应密钥；找不到匹配时再尝试两种通道的密钥都验一次
    wechat_appid = current_app.config.get("XUNHU_PAY_WECHAT_APPID", "")
    wechat_key = current_app.config.get("XUNHU_PAY_WECHAT_KEY", "")
    alipay_appid = current_app.config.get("XUNHU_PAY_ALIPAY_APPID", "")
    alipay_key = current_app.config.get("XUNHU_PAY_ALIPAY_KEY", "")

    candidate_keys = []
    if callback_appid and callback_appid == wechat_appid and wechat_key:
        candidate_keys.append(wechat_key)
    elif callback_appid and callback_appid == alipay_appid and alipay_key:
        candidate_keys.append(alipay_key)
    else:
        # 未匹配到 appid：把两种密钥都尝试一次，避免遗漏（兼容旧订单）
        if wechat_key:
            candidate_keys.append(wechat_key)
        if alipay_key:
            candidate_keys.append(alipay_key)
        # 旧变量名最后兜底
        legacy_key = current_app.config.get("XUNHU_PAY_KEY", "")
        if legacy_key and legacy_key not in candidate_keys:
            candidate_keys.append(legacy_key)

    if not candidate_keys:
        logger.error("虎皮椒回调拒绝：服务端未配置任何支付密钥")
        return "FAIL", 503

    verified = any(hmac.compare_digest(callback_hash, xunhu_sign(params, k)) for k in candidate_keys)
    if not verified:
        logger.warning(f"虎皮椒回调验签失败: order={params.get('trade_order_id')}, appid={callback_appid}")
        return "FAIL", 400

    # 检查支付状态
    trade_status = params.get("status", "")
    if trade_status != "OD":
        logger.info(f"虎皮椒回调非成功状态: {trade_status}, order={params.get('trade_order_id')}")
        return "success", 200

    order_no = params.get("trade_order_id", "")
    trade_no = params.get("transaction_id", "")
    reported_total_fee = params.get("total_fee", "")

    if not order_no:
        return "FAIL", 400

    try:
        # 行锁加载订单，避免并发回调重复处理
        order_query = PaymentOrder.query.filter_by(order_no=order_no)
        try:
            order = order_query.with_for_update().first()
        except Exception:
            order = order_query.first()

        if not order:
            logger.error(f"虎皮椒回调订单不存在: {order_no}")
            return "FAIL", 400

        # 幂等：已支付的订单直接返回成功，不重复发放
        if order.status == 'paid':
            return "success", 200

        # 金额二次比对：回调金额必须与订单金额一致（单位：元）
        try:
            reported_fen = int(round(float(reported_total_fee) * 100))
        except (ValueError, TypeError):
            logger.error(f"虎皮椒回调金额格式错误: order={order_no}, total_fee={reported_total_fee}")
            return "FAIL", 400

        if reported_fen != order.amount_fen:
            logger.error(
                f"虎皮椒回调金额不一致: order={order_no}, expected={order.amount_fen}fen, got={reported_fen}fen"
            )
            db.session.rollback()
            return "FAIL", 400

        # 更新订单状态
        order.status = 'paid'
        order.trade_no = trade_no
        order.paid_at = datetime.utcnow()

        if order.order_type == 'recharge':
            total_coins = order.coins_amount + order.bonus_coins
            ink_coin = InkCoin.query.filter_by(user_id=order.user_id).first()
            if not ink_coin:
                ink_coin = InkCoin(user_id=order.user_id, balance=0)
                db.session.add(ink_coin)
                db.session.flush()

            tier_info = RECHARGE_TIERS.get(order.plan_key, {})
            reason = f"充值 {tier_info.get('name', '')}包 ¥{order.amount_fen / 100}"
            ink_coin.add_coins(total_coins, reason)

        elif order.order_type == 'membership':
            plan_info = MEMBERSHIP_PLANS.get(order.plan_key, {})
            duration_days = plan_info.get("duration_days", 30)

            membership = Membership.query.filter_by(user_id=order.user_id).first()
            now = datetime.utcnow()

            if membership:
                if membership.is_active():
                    new_expires = membership.expires_at + timedelta(days=duration_days)
                else:
                    new_expires = now + timedelta(days=duration_days)

                membership.plan = plan_info.get("plan_type", "monthly")
                membership.status = 'active'
                membership.expires_at = new_expires
                # is_first_month=True 表示"已使用过首月破冰价"，仅置位不清除
                if order.plan_key == "monthly_first":
                    membership.is_first_month = True
            else:
                membership = Membership(
                    user_id=order.user_id,
                    plan=plan_info.get("plan_type", "monthly"),
                    status='active',
                    is_first_month=(order.plan_key == "monthly_first"),
                    started_at=now,
                    expires_at=now + timedelta(days=duration_days),
                )
                db.session.add(membership)

            # VIP 激活/续期每月赠送 600 墨币：与订单状态在同一事务内完成
            # order.status 在事务开始时已锁定为 paid，重复回调会在前面的 if order.status == 'paid' 处直接返回
            ink_coin = InkCoin.query.filter_by(user_id=order.user_id).first()
            if not ink_coin:
                ink_coin = InkCoin(user_id=order.user_id, balance=0)
                db.session.add(ink_coin)
                db.session.flush()
            ink_coin.add_coins(600, f'VIP 激活/续期赠送墨币（订单 {order_no}）')

        db.session.commit()
        logger.info(f"虎皮椒回调处理成功: order={order_no}, type={order.order_type}")
        return "success", 200

    except Exception as e:
        db.session.rollback()
        logger.error(f"虎皮椒回调处理异常: order={order_no}, err={e}", exc_info=True)
        return "FAIL", 500


@payment_bp.route("/order-status/<order_no>", methods=["GET"])
@require_auth
def get_order_status(user, order_no):
    """查询订单支付状态（前端轮询用）"""
    from app.models.payment import PaymentOrder

    order = PaymentOrder.query.filter_by(
        order_no=order_no,
        user_id=user.id,
    ).first()

    if not order:
        return make_error_response("订单不存在", error_code="ORDER_NOT_FOUND", status_code=404)

    return make_success_response(data={"order": order.to_dict()})


@payment_bp.route("/membership", methods=["GET"])
@require_auth
def get_membership(user):
    """获取当前会员状态"""
    from app.models.payment import Membership

    membership = Membership.query.filter_by(user_id=user.id).first()

    if not membership:
        return make_success_response(data={
            "has_membership": False,
            "membership": None,
        })

    # 检查是否过期，自动更新状态
    if membership.status == 'active' and not membership.is_active():
        membership.status = 'expired'
        db.session.commit()

    return make_success_response(data={
        "has_membership": membership.is_active(),
        "membership": membership.to_dict(),
    })
