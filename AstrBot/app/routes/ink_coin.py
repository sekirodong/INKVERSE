"""
墨币相关路由
处理墨币查询、消费确认等 API
"""
from flask import Blueprint, request
from app.utils.decorators import require_auth
from app.utils.response import make_success_response, make_error_response
from app.services.ink_coin_service import InkCoinService
from app.pricing_config import get_all_prices, get_feature_price, FEATURE_NAMES
import logging

logger = logging.getLogger(__name__)

ink_coin_bp = Blueprint('ink_coin', __name__, url_prefix='/api/ink-coins')


@ink_coin_bp.route('/balance', methods=['GET'])
@require_auth
def get_balance(user):
    """
    获取墨币余额
    
    Returns:
        {
            "ok": true,
            "data": {
                "balance": 100,
                "total_earned": 150,
                "total_spent": 50
            }
        }
    """
    try:
        summary = InkCoinService.get_account_summary(user.id)
        return make_success_response(data=summary)
    except Exception as e:
        logger.error(f"Error getting balance: {e}")
        return make_error_response("获取余额失败", error_code="BALANCE_ERROR", status_code=500)


@ink_coin_bp.route('/transactions', methods=['GET'])
@require_auth
def get_transactions(user):
    """
    获取交易记录
    
    Query Params:
        limit: 返回数量（默认 20）
        offset: 偏移量（默认 0）
    
    Returns:
        {
            "ok": true,
            "data": {
                "transactions": [...]
            }
        }
    """
    try:
        limit = max(1, min(int(request.args.get('limit', 20)), 100))
        offset = max(0, int(request.args.get('offset', 0)))

        transactions = InkCoinService.get_transactions(user.id, limit, offset)
        
        return make_success_response(data={
            "transactions": transactions,
            "limit": limit,
            "offset": offset
        })
    except Exception as e:
        logger.error(f"Error getting transactions: {e}")
        return make_error_response("获取交易记录失败", error_code="TRANSACTION_ERROR", status_code=500)


@ink_coin_bp.route('/prices', methods=['GET'])
def get_prices():
    """
    获取所有功能的价格列表（无需认证）
    
    Returns:
        {
            "ok": true,
            "data": {
                "prices": {...},
                "categories": {...},
                "names": {...},
                "descriptions": {...}
            }
        }
    """
    try:
        prices = get_all_prices()
        return make_success_response(data=prices)
    except Exception as e:
        logger.error(f"Error getting prices: {e}")
        return make_error_response("获取价格失败", error_code="PRICE_ERROR", status_code=500)


@ink_coin_bp.route('/check-price', methods=['POST'])
@require_auth
def check_price(user):
    """
    检查功能价格（考虑会员折扣）
    
    Request Body:
        {
            "feature_key": "bazi_basic"
        }
    
    Returns:
        {
            "ok": true,
            "data": {
                "feature_key": "bazi_basic",
                "feature_name": "八字排盘（基础版）",
                "price": 10,
                "original_price": 10,
                "has_discount": false,
                "can_afford": true,
                "current_balance": 100
            }
        }
    """
    try:
        data = request.get_json()
        feature_key = data.get('feature_key')
        
        if not feature_key:
            return make_error_response("缺少 feature_key 参数", error_code="MISSING_PARAMETER", status_code=400)
        
        if feature_key not in FEATURE_NAMES:
            return make_error_response("功能不存在", error_code="INVALID_FEATURE", status_code=400)
        
        # 获取用户会员状态
        has_membership = hasattr(user, 'membership') and user.membership and user.membership.is_active()
        membership_type = user.membership.plan if has_membership else None
        
        # 获取价格
        from app.pricing_config import FEATURE_PRICES
        original_price = FEATURE_PRICES.get(feature_key, 0)
        final_price = get_feature_price(feature_key, has_membership, membership_type)
        
        # 获取余额
        balance = InkCoinService.get_balance(user.id)
        
        return make_success_response(data={
            "feature_key": feature_key,
            "feature_name": FEATURE_NAMES[feature_key],
            "price": final_price,
            "original_price": original_price,
            "has_discount": final_price < original_price,
            "discount_rate": (1 - final_price / original_price) if original_price > 0 else 0,
            "can_afford": balance >= final_price,
            "current_balance": balance,
            "is_free": final_price == 0
        })
        
    except Exception as e:
        logger.error(f"Error checking price: {e}")
        return make_error_response("检查价格失败", error_code="PRICE_CHECK_ERROR", status_code=500)


@ink_coin_bp.route('/consume', methods=['POST'])
@require_auth
def consume_coins(user):
    """
    消费墨币（使用功能前调用）
    
    Request Body:
        {
            "feature_key": "bazi_basic",
            "extra_info": {
                "detail": "查询 2024 年运势"
            }
        }
    
    Returns:
        {
            "ok": true,
            "data": {
                "success": true,
                "message": "成功消费 10 墨币",
                "balance": 90,
                "cost": 10,
                "transaction_id": 123
            }
        }
    """
    try:
        data = request.get_json()
        feature_key = data.get('feature_key')
        extra_info = data.get('extra_info', {})
        
        if not feature_key:
            return make_error_response("缺少 feature_key 参数", error_code="MISSING_PARAMETER", status_code=400)
        
        # 执行消费
        result = InkCoinService.consume_for_feature(user.id, feature_key, extra_info)
        
        if result['success']:
            return make_success_response(data=result)
        else:
            # 余额不足或其他错误
            return make_error_response(
                result['message'],
                error_code="CONSUME_FAILED",
                status_code=400,
                details={
                    'balance': result.get('balance', 0),
                    'cost': result.get('cost', 0),
                    'shortage': result.get('shortage', 0)
                }
            )
        
    except Exception as e:
        logger.error(f"Error consuming coins: {e}")
        return make_error_response("消费失败", error_code="CONSUME_ERROR", status_code=500)


@ink_coin_bp.route('/daily-checkin', methods=['POST'])
@require_auth
def daily_checkin(user):
    """
    每日签到领取墨币
    
    Returns:
        {
            "ok": true,
            "data": {
                "success": true,
                "reward": 5,
                "balance": 105,
                "message": "签到成功，获得 5 墨币"
            }
        }
    """
    try:
        from app.pricing_config import DAILY_CHECKIN_REWARD
        from datetime import datetime, timedelta
        
        # 检查今天是否已签到（简化实现，实际应该用专门的签到表）
        account = InkCoinService.get_or_create_account(user.id)
        if not account:
            return make_error_response("账户异常", error_code="ACCOUNT_ERROR", status_code=500)
        
        # 检查最近一次签到交易
        from app.models.ink_coin import InkCoinTransaction
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        recent_checkin = InkCoinTransaction.query.filter(
            InkCoinTransaction.account_id == account.id,
            InkCoinTransaction.reason.like('%每日签到%'),
            InkCoinTransaction.created_at >= today_start
        ).first()
        
        if recent_checkin:
            return make_error_response(
                "今日已签到",
                error_code="ALREADY_CHECKED_IN",
                status_code=400,
                details={'balance': account.balance}
            )
        
        # 发放签到奖励
        success = InkCoinService.add_coins(user.id, DAILY_CHECKIN_REWARD, '每日签到奖励')
        
        if success:
            new_balance = InkCoinService.get_balance(user.id)
            return make_success_response(data={
                "success": True,
                "reward": DAILY_CHECKIN_REWARD,
                "balance": new_balance,
                "message": f"签到成功，获得 {DAILY_CHECKIN_REWARD} 墨币"
            })
        else:
            return make_error_response("签到失败", error_code="CHECKIN_ERROR", status_code=500)
        
    except Exception as e:
        logger.error(f"Error in daily checkin: {e}")
        return make_error_response("签到失败", error_code="CHECKIN_ERROR", status_code=500)
