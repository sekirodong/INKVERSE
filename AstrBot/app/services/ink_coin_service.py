"""
墨币服务层
处理墨币的充值、消费、查询等业务逻辑
"""
import logging
from typing import Optional, Dict, Any, List
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

from app.extensions import db
from app.models.ink_coin import InkCoin, InkCoinTransaction
from app.models.user import User
from app.pricing_config import (
    get_feature_price,
    FEATURE_NAMES,
    FEATURE_DESCRIPTIONS,
    FREE_COINS_ON_REGISTER
)

logger = logging.getLogger(__name__)


def _lock_account(user_id: int) -> Optional[InkCoin]:
    """行级锁加载墨币账户，避免并发扣款时余额穿透。SQLite 不支持 with_for_update 时回退普通查询。"""
    try:
        query = InkCoin.query.filter_by(user_id=user_id)
        # 仅 PostgreSQL / MySQL 等支持 SELECT FOR UPDATE，SQLite 会抛 NotImplementedError
        try:
            return query.with_for_update().first()
        except Exception:
            return query.first()
    except SQLAlchemyError as e:
        logger.error(f"Failed to lock ink coin account for user {user_id}: {e}")
        return None


class InkCoinService:
    """墨币服务"""
    
    @staticmethod
    def get_or_create_account(user_id: int) -> Optional[InkCoin]:
        """
        获取或创建墨币账户
        
        Args:
            user_id: 用户 ID
        
        Returns:
            InkCoin: 墨币账户对象
        """
        try:
            account = InkCoin.query.filter_by(user_id=user_id).first()
            
            if not account:
                # 创建新账户，赠送注册奖励
                account = InkCoin(
                    user_id=user_id,
                    balance=FREE_COINS_ON_REGISTER,
                    total_earned=FREE_COINS_ON_REGISTER
                )
                db.session.add(account)
                db.session.flush()  # Needed to get account.id from DB before creating transaction
                
                # 记录注册奖励交易
                transaction = InkCoinTransaction(
                    account_id=account.id,
                    amount=FREE_COINS_ON_REGISTER,
                    transaction_type='earn',
                    reason='新用户注册奖励'
                )
                db.session.add(transaction)
                
                db.session.commit()
                logger.info(f"Created ink coin account for user {user_id} with {FREE_COINS_ON_REGISTER} coins")
            
            return account
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting/creating ink coin account: {e}")
            db.session.rollback()
            return None
    
    @staticmethod
    def get_balance(user_id: int) -> int:
        """
        获取用户墨币余额
        
        Args:
            user_id: 用户 ID
        
        Returns:
            int: 墨币余额
        """
        account = InkCoinService.get_or_create_account(user_id)
        return account.balance if account else 0
    
    @staticmethod
    def check_balance(user_id: int, required_amount: int) -> bool:
        """
        检查余额是否足够
        
        Args:
            user_id: 用户 ID
            required_amount: 需要的墨币数量
        
        Returns:
            bool: 余额是否足够
        """
        balance = InkCoinService.get_balance(user_id)
        return balance >= required_amount
    
    @staticmethod
    def consume_for_feature(user_id: int, feature_key: str, 
                           extra_info: Optional[Dict[str, Any]] = None,
                           auto_commit: bool = True) -> Dict[str, Any]:
        """
        为使用功能消费墨币
        
        Args:
            user_id: 用户 ID
            feature_key: 功能键（如 'bazi_basic'）
            extra_info: 额外信息（如具体的问题、参数等）
        
        Returns:
            dict: 操作结果
                {
                    'success': bool,
                    'message': str,
                    'balance': int,  # 剩余余额
                    'cost': int,     # 本次消费
                    'transaction_id': int  # 交易 ID
                }
        """
        try:
            # 1. 确保账户存在（首次访问会自动创建并赠送注册奖励）
            ensured = InkCoinService.get_or_create_account(user_id)
            if not ensured:
                return {
                    'success': False,
                    'message': '账户异常，请联系客服',
                    'balance': 0,
                    'cost': 0
                }

            # 2. 检查功能是否存在
            if feature_key not in FEATURE_NAMES:
                return {
                    'success': False,
                    'message': '功能不存在',
                    'balance': ensured.balance,
                    'cost': 0
                }

            # 3. 获取价格（考虑会员折扣）
            user = User.query.get(user_id)
            has_membership = user and hasattr(user, 'membership') and user.membership and user.membership.is_active()
            membership_type = user.membership.plan if has_membership else None

            cost = get_feature_price(feature_key, has_membership, membership_type)

            # 4. 免费功能直接返回成功
            if cost == 0:
                return {
                    'success': True,
                    'message': '该功能免费使用',
                    'balance': ensured.balance,
                    'cost': 0,
                    'is_free': True
                }

            # 5. 加行级锁，原子地完成 check + spend，避免并发超支
            account = _lock_account(user_id)
            if not account:
                return {
                    'success': False,
                    'message': '账户异常，请联系客服',
                    'balance': 0,
                    'cost': cost
                }

            if account.balance < cost:
                return {
                    'success': False,
                    'message': f'墨币不足，需要 {cost} 墨币，当前余额 {account.balance}',
                    'balance': account.balance,
                    'cost': cost,
                    'shortage': cost - account.balance
                }

            # 6. 扣除墨币
            feature_name = FEATURE_NAMES[feature_key]
            reason = f'使用功能：{feature_name}'
            if extra_info:
                reason += f' ({extra_info.get("detail", "")})'

            success = account.spend_coins(cost, reason)

            if not success:
                return {
                    'success': False,
                    'message': '扣款失败',
                    'balance': account.balance,
                    'cost': cost
                }

            if auto_commit:
                db.session.commit()

            # 7. 获取交易 ID
            latest_transaction = InkCoinTransaction.query.filter_by(
                account_id=account.id
            ).order_by(InkCoinTransaction.created_at.desc()).first()

            logger.info(f"User {user_id} consumed {cost} coins for {feature_key}")

            return {
                'success': True,
                'message': f'成功消费 {cost} 墨币',
                'balance': account.balance,
                'cost': cost,
                'transaction_id': latest_transaction.id if latest_transaction else None,
                'feature_name': feature_name
            }

        except SQLAlchemyError as e:
            logger.error(f"Error consuming coins: {e}", exc_info=True)
            db.session.rollback()
            return {
                'success': False,
                'message': '系统错误，请稍后重试',
                'balance': 0,
                'cost': 0
            }
    
    @staticmethod
    def add_coins(user_id: int, amount: int, reason: str, auto_commit: bool = True) -> bool:
        """
        增加墨币（充值、奖励等）
        
        Args:
            user_id: 用户 ID
            amount: 增加的墨币数量
            reason: 原因
        
        Returns:
            bool: 是否成功
        """
        try:
            # 确保账户存在
            ensured = InkCoinService.get_or_create_account(user_id)
            if not ensured:
                return False

            # 加行级锁，避免并发加币时丢失更新
            account = _lock_account(user_id)
            if not account:
                return False

            success = account.add_coins(amount, reason)
            if success:
                if auto_commit:
                    db.session.commit()
                logger.info(f"Added {amount} coins to user {user_id}: {reason}")

            return success

        except SQLAlchemyError as e:
            logger.error(f"Error adding coins: {e}", exc_info=True)
            db.session.rollback()
            return False
    
    @staticmethod
    def get_transactions(user_id: int, limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
        """
        获取交易记录
        
        Args:
            user_id: 用户 ID
            limit: 返回数量
            offset: 偏移量
        
        Returns:
            list: 交易记录列表
        """
        try:
            account = InkCoinService.get_or_create_account(user_id)
            if not account:
                return []
            
            transactions = InkCoinTransaction.query.filter_by(
                account_id=account.id
            ).order_by(
                InkCoinTransaction.created_at.desc()
            ).limit(limit).offset(offset).all()
            
            return [t.to_dict() for t in transactions]
            
        except SQLAlchemyError as e:
            logger.error(f"Error getting transactions: {e}")
            return []
    
    @staticmethod
    def get_account_summary(user_id: int) -> Dict[str, Any]:
        """
        获取账户摘要
        
        Args:
            user_id: 用户 ID
        
        Returns:
            dict: 账户摘要
        """
        account = InkCoinService.get_or_create_account(user_id)
        if not account:
            return {
                'balance': 0,
                'total_earned': 0,
                'total_spent': 0,
                'recent_transactions': []
            }
        
        recent_transactions = InkCoinService.get_transactions(user_id, limit=5)
        
        return {
            'balance': account.balance,
            'total_earned': account.total_earned,
            'total_spent': account.total_spent,
            'recent_transactions': recent_transactions,
            'updated_at': account.updated_at.isoformat() if account.updated_at else None
        }
