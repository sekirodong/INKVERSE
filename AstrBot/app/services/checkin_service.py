"""
签到服务
管理用户每日签到状态和墨币余额
优先使用 Redis 存储签到状态，当 Redis 不可用时自动降级为数据库 + 进程内存模式。
"""
import json
import logging
from datetime import date, datetime
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class CheckinService:
    """签到服务类 - 支持 Redis 与 DB-only 自动降级"""

    CHECKIN_PREFIX = "astryx:checkin:"
    COINS_PREFIX = "astryx:coins:"
    CHECKIN_TTL = 172800

    # Redis 不可用时的进程内待领取状态缓存
    _memory_checkin: Dict[int, Dict[str, Any]] = {}

    @classmethod
    def _get_redis_client(cls):
        """动态获取 Redis 客户端（可能为 None）"""
        from app.extensions import redis_client
        return redis_client

    @classmethod
    def _get_checkin_key(cls, user_id: int) -> str:
        return f"{cls.CHECKIN_PREFIX}{user_id}"

    @classmethod
    def _get_coins_key(cls, user_id: int) -> str:
        return f"{cls.COINS_PREFIX}{user_id}"

    @classmethod
    def _is_admin(cls, user) -> bool:
        try:
            return bool(getattr(user, "is_admin", False))
        except Exception:
            return False

    @classmethod
    def _load_today_db_record(cls, user_id: int):
        from app.models.fortune_record import FortuneRecord
        return FortuneRecord.query.filter_by(user_id=user_id, fortune_date=date.today()).first()

    @classmethod
    def _load_db_coins(cls, user_id: int) -> int:
        from app.models.ink_coin import InkCoin
        ink_coin = InkCoin.query.filter_by(user_id=user_id).first()
        return int(ink_coin.balance) if ink_coin else 0

    @classmethod
    def get_checkin_status(cls, user_id: int) -> Dict[str, Any]:
        """获取用户签到状态（Redis 优先，自动降级至数据库/内存）"""
        try:
            redis_client = cls._get_redis_client()

            from app.models.user import User
            user = User.query.get(user_id)
            is_admin = bool(user and cls._is_admin(user))

            checkin_data_dict: Optional[Dict[str, Any]] = None
            total_coins: Optional[int] = None

            if redis_client:
                checkin_raw = redis_client.get(cls._get_checkin_key(user_id))
                if checkin_raw:
                    checkin_data_dict = json.loads(checkin_raw)
                coins_raw = redis_client.get(cls._get_coins_key(user_id))
                if coins_raw is not None:
                    total_coins = int(coins_raw)
            else:
                checkin_data_dict = cls._memory_checkin.get(user_id)

            if total_coins is None:
                total_coins = cls._load_db_coins(user_id)
                if redis_client:
                    redis_client.set(cls._get_coins_key(user_id), total_coins)

            today = date.today().isoformat()
            checked_in_today = False
            pending_coins = 0
            last_fortune = None

            if checkin_data_dict:
                checkin_date = checkin_data_dict.get("date")
                if is_admin:
                    checked_in_today = False
                    pending_coins = checkin_data_dict.get("pending_coins", 0)
                else:
                    checked_in_today = checkin_date == today
                    pending_coins = checkin_data_dict.get("pending_coins", 0) if checkin_date == today else 0

                if (is_admin and not checkin_data_dict.get("claimed", False)) or (
                    not is_admin and checkin_date == today
                ):
                    last_fortune = {
                        "fortune_key": checkin_data_dict.get("fortune_key"),
                        "story_index": checkin_data_dict.get("story_index"),
                        "coins": checkin_data_dict.get("coins", 0),
                        "title": checkin_data_dict.get("title"),
                        "stars": checkin_data_dict.get("stars"),
                        "icon": checkin_data_dict.get("icon"),
                        "story_text": checkin_data_dict.get("story_text"),
                        "yi": checkin_data_dict.get("yi"),
                        "ji": checkin_data_dict.get("ji"),
                    }

            # 数据库兜底：即使缓存丢失或重启，非管理员今日已抽过签也不会重复插入触发 UNIQUE 冲突
            if not is_admin and not checked_in_today:
                db_rec = cls._load_today_db_record(user_id)
                if db_rec:
                    checked_in_today = True
                    last_fortune = {
                        "fortune_key": db_rec.fortune_key,
                        "story_index": db_rec.story_index,
                        "coins": db_rec.coins_earned,
                        "title": db_rec.title,
                        "stars": db_rec.stars,
                        "icon": db_rec.icon,
                        "story_text": db_rec.story_text,
                        "yi": db_rec.yi or [],
                        "ji": db_rec.ji or [],
                    }

            return {
                "checked_in_today": checked_in_today,
                "total_coins": int(total_coins),
                "pending_coins": int(pending_coins),
                "last_fortune": last_fortune,
                "is_admin": is_admin,
            }
        except Exception as e:
            logger.error(f"获取签到状态失败: {e}")
            return {
                "checked_in_today": False,
                "total_coins": 0,
                "pending_coins": 0,
                "last_fortune": None,
                "is_admin": False,
            }

    @classmethod
    def can_draw(cls, user_id: int) -> tuple[bool, str]:
        """检查用户是否可以抽签"""
        from app.models.user import User
        user = User.query.get(user_id)
        is_admin = bool(user and cls._is_admin(user))

        status = cls.get_checkin_status(user_id)

        if is_admin:
            if status["pending_coins"] > 0:
                return False, "请先领取待领取的墨币"
            return True, ""

        if status["checked_in_today"]:
            return False, "今日已签到"

        if status["pending_coins"] > 0:
            return False, "请先领取待领取的墨币"

        return True, ""

    @classmethod
    def save_draw_result(
        cls,
        user_id: int,
        fortune_key: str,
        story_index: int,
        coins: int,
        title: str = None,
        stars: int = None,
        icon: str = None,
        story_text: str = None,
        yi: list = None,
        ji: list = None,
    ) -> bool:
        """保存抽签结果（待领取状态）"""
        try:
            data = {
                "date": date.today().isoformat(),
                "fortune_key": fortune_key,
                "story_index": story_index,
                "coins": coins,
                "pending_coins": coins,
                "claimed": False,
                "draw_time": datetime.utcnow().isoformat(),
                "title": title,
                "stars": stars,
                "icon": icon,
                "story_text": story_text,
                "yi": yi,
                "ji": ji,
            }

            redis_client = cls._get_redis_client()
            if redis_client:
                redis_client.setex(cls._get_checkin_key(user_id), cls.CHECKIN_TTL, json.dumps(data))
            else:
                cls._memory_checkin[user_id] = data
            return True
        except Exception as e:
            logger.error(f"保存抽签结果失败: {e}")
            return False

    @classmethod
    def claim_reward(cls, user_id: int) -> tuple[bool, int, str]:
        """领取墨币奖励"""
        try:
            redis_client = cls._get_redis_client()

            from app.models.user import User
            user = User.query.get(user_id)
            is_admin = bool(user and cls._is_admin(user))

            if redis_client:
                raw = redis_client.get(cls._get_checkin_key(user_id))
                data = json.loads(raw) if raw else None
            else:
                data = cls._memory_checkin.get(user_id)

            if not data:
                return False, 0, "没有待领取的奖励"

            today = date.today().isoformat()
            if not is_admin and data.get("date") != today:
                return False, 0, "签到数据已过期"

            if data.get("claimed", False):
                return False, 0, "今日已领取"

            pending_coins = int(data.get("pending_coins", 0))
            if pending_coins <= 0:
                return False, 0, "没有待领取的墨币"

            data["claimed"] = True
            data["pending_coins"] = 0
            data["claim_time"] = datetime.utcnow().isoformat()

            if redis_client:
                coins_key = cls._get_coins_key(user_id)
                current_coins = redis_client.get(coins_key)
                new_total = (int(current_coins) if current_coins else 0) + pending_coins
                redis_client.set(coins_key, new_total)
                redis_client.setex(cls._get_checkin_key(user_id), cls.CHECKIN_TTL, json.dumps(data))
            else:
                cls._memory_checkin[user_id] = data

            return True, pending_coins, f"成功领取 {pending_coins} 墨币"
        except Exception as e:
            logger.error(f"领取奖励失败: {e}")
            return False, 0, "领取失败，请稍后重试"

    @classmethod
    def get_total_coins(cls, user_id: int) -> int:
        """获取用户累计墨币"""
        try:
            redis_client = cls._get_redis_client()
            if redis_client:
                coins = redis_client.get(cls._get_coins_key(user_id))
                if coins is not None:
                    return int(coins)
            return cls._load_db_coins(user_id)
        except Exception as e:
            logger.error(f"获取墨币失败: {e}")
            return 0
