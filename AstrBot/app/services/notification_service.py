"""
通知服务
采用拉取模型（Pull Model）+ 高水位线（High-water Mark）机制
实现高性能的站内通知系统
"""
import logging
from app.extensions import db, redis_client
from app.models.system_announcement import SystemAnnouncement
from app.models.user import User
from app.utils.cache_keys import CacheKeys

logger = logging.getLogger(__name__)


class NotificationService:
    """
    通知服务类
    
    核心机制：
    1. 拉取模型（Pull Model）：用户主动拉取通知，而非系统推送
    2. 高水位线（High-water Mark）：用户记录已读的最新公告ID
    3. Redis缓存：缓存最新公告ID，减少数据库查询
    """
    
    # Redis Key 前缀
    LATEST_ANNOUNCEMENT_KEY = 'astryx:latest_announcement_id'
    ANNOUNCEMENT_CACHE_TTL = 3600  # 公告缓存1小时
    
    @staticmethod
    def get_latest_announcement_id():
        """
        获取最新的公告ID（从Redis缓存）
        
        Returns:
            int: 最新公告ID，如果没有公告则返回0
        """
        try:
            # 尝试从Redis获取
            cached_id = redis_client.get(NotificationService.LATEST_ANNOUNCEMENT_KEY)
            if cached_id:
                return int(cached_id)
            
            # Redis中没有，从数据库查询
            latest = SystemAnnouncement.query.filter_by(is_active=True).order_by(
                SystemAnnouncement.id.desc()
            ).first()
            
            if latest:
                # 更新Redis缓存
                redis_client.set(
                    NotificationService.LATEST_ANNOUNCEMENT_KEY,
                    latest.id,
                    ex=NotificationService.ANNOUNCEMENT_CACHE_TTL
                )
                return latest.id
            
            return 0
            
        except Exception as e:
            logger.error(f"获取最新公告ID失败: {e}")
            # Redis失败时，直接查询数据库
            try:
                latest = SystemAnnouncement.query.filter_by(is_active=True).order_by(
                    SystemAnnouncement.id.desc()
                ).first()
                return latest.id if latest else 0
            except Exception as db_error:
                logger.error(f"数据库查询最新公告ID失败: {db_error}")
                return 0
    
    @staticmethod
    def check_unread_status(user_id):
        """
        检查用户是否有未读通知（毫秒级响应）
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: {"has_unread": bool, "latest_id": int, "user_read_id": int}
        """
        try:
            # 1. 从Redis获取最新公告ID（极快）
            latest_id = NotificationService.get_latest_announcement_id()
            
            # 2. 查询用户的已读高水位线
            user = User.query.get(user_id)
            if not user:
                return {"has_unread": False, "latest_id": 0, "user_read_id": 0}
            
            user_read_id = user.last_read_announcement_id
            
            # 3. 比较：如果最新ID > 用户已读ID，则有未读
            has_unread = latest_id > user_read_id
            
            return {
                "has_unread": has_unread,
                "latest_id": latest_id,
                "user_read_id": user_read_id,
                "unread_count": latest_id - user_read_id if has_unread else 0
            }
            
        except Exception as e:
            logger.error(f"检查未读状态失败 (user_id={user_id}): {e}")
            return {"has_unread": False, "latest_id": 0, "user_read_id": 0}
    
    @staticmethod
    def get_announcement_list(page=1, per_page=20):
        """
        获取公告列表（分页）
        
        Args:
            page: 页码（从1开始）
            per_page: 每页数量
            
        Returns:
            dict: {"items": [...], "total": int, "page": int, "per_page": int}
        """
        try:
            # 查询激活的公告，按优先级和创建时间倒序
            query = SystemAnnouncement.query.filter_by(is_active=True).order_by(
                SystemAnnouncement.priority.desc(),
                SystemAnnouncement.created_at.desc()
            )
            
            # 分页
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            return {
                "items": [item.to_dict() for item in pagination.items],
                "total": pagination.total,
                "page": pagination.page,
                "per_page": pagination.per_page,
                "pages": pagination.pages
            }
            
        except Exception as e:
            logger.error(f"获取公告列表失败: {e}")
            return {"items": [], "total": 0, "page": page, "per_page": per_page, "pages": 0}

    @staticmethod
    def get_admin_announcement_list(page=1, per_page=20):
        """
        获取全部公告列表（管理员功能：包含已禁用的）
        """
        try:
            query = SystemAnnouncement.query.order_by(
                SystemAnnouncement.created_at.desc()
            )
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            return {
                "items": [item.to_dict() for item in pagination.items],
                "total": pagination.total,
                "page": pagination.page,
                "per_page": pagination.per_page,
                "pages": pagination.pages
            }
        except Exception as e:
            logger.error(f"获取全部公告列表失败: {e}")
            return {"items": [], "total": 0, "page": page, "per_page": per_page, "pages": 0}
            
    @staticmethod
    def mark_all_read(user_id):
        """
        标记全部已读（更新用户的高水位线）
        
        Args:
            user_id: 用户ID
            
        Returns:
            tuple: (success: bool, error: str or None)
        """
        try:
            # 1. 获取最新公告ID
            latest_id = NotificationService.get_latest_announcement_id()
            
            # 2. 更新用户的高水位线
            user = User.query.get(user_id)
            if not user:
                return False, "用户不存在"
            
            user.last_read_announcement_id = latest_id
            db.session.commit()
            
            logger.info(f"用户 {user_id} 标记全部已读，高水位线更新为 {latest_id}")
            return True, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"标记全部已读失败 (user_id={user_id}): {e}")
            return False, str(e)
    
    @staticmethod
    def create_announcement(title, content, priority=0):
        """
        创建新公告（管理员功能）
        
        Args:
            title: 公告标题
            content: 公告内容
            priority: 优先级（默认0）
            
        Returns:
            tuple: (announcement: SystemAnnouncement or None, error: str or None)
        """
        try:
            announcement = SystemAnnouncement(
                title=title,
                content=content,
                priority=priority
            )
            
            db.session.add(announcement)
            db.session.commit()
            
            # 更新Redis缓存
            redis_client.set(
                NotificationService.LATEST_ANNOUNCEMENT_KEY,
                announcement.id,
                ex=NotificationService.ANNOUNCEMENT_CACHE_TTL
            )
            
            logger.info(f"创建新公告成功: {announcement.id} - {title}")
            return announcement, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"创建公告失败: {e}")
            return None, str(e)
    
    @staticmethod
    def update_announcement_status(announcement_id, is_active):
        """
        更新公告状态（管理员功能）
        """
        try:
            announcement = SystemAnnouncement.query.get(announcement_id)
            if not announcement:
                return False, "公告不存在"
                
            announcement.is_active = is_active
            db.session.commit()
            
            # 重新计算Redis最高水位线
            latest = SystemAnnouncement.query.filter_by(is_active=True).order_by(
                SystemAnnouncement.id.desc()
            ).first()
            if latest:
                redis_client.set(NotificationService.LATEST_ANNOUNCEMENT_KEY, latest.id, ex=NotificationService.ANNOUNCEMENT_CACHE_TTL)
            else:
                redis_client.delete(NotificationService.LATEST_ANNOUNCEMENT_KEY)
                
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新公告状态失败: {e}")
            return False, str(e)

    @staticmethod
    def delete_announcement(announcement_id):
        """
        删除公告（管理员功能）
        """
        try:
            announcement = SystemAnnouncement.query.get(announcement_id)
            if not announcement:
                return False, "公告不存在"
                
            db.session.delete(announcement)
            db.session.commit()
            
            # 重新计算Redis最高水位线
            latest = SystemAnnouncement.query.filter_by(is_active=True).order_by(
                SystemAnnouncement.id.desc()
            ).first()
            if latest:
                redis_client.set(NotificationService.LATEST_ANNOUNCEMENT_KEY, latest.id, ex=NotificationService.ANNOUNCEMENT_CACHE_TTL)
            else:
                redis_client.delete(NotificationService.LATEST_ANNOUNCEMENT_KEY)
                
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"删除公告失败: {e}")
            return False, str(e)
            
    @staticmethod
    def init_welcome_announcement():
        """
        初始化欢迎公告（系统启动时调用）
        如果数据库中没有公告，则创建默认的欢迎公告
        
        Returns:
            bool: 是否成功创建
        """
        try:
            # 检查是否已有公告
            existing = SystemAnnouncement.query.first()
            if existing:
                logger.info("已存在公告，跳过初始化")
                return True
            
            # 创建欢迎公告
            welcome_content = """亲爱的探索者，见字如面。

欢迎踏入「墨见浮生 Astryx」。在这个喧嚣的现世中，我们为你构建了一处向内探索的静谧空间。

这里既有八字排盘与灵宫九数的古老底蕴，帮你洞悉先天的生命轨迹；也有灵魂 MBTI 与 AI 导师的现代启示，陪你解析当下的内心回音。

无论你是来寻一个解答，还是求一次共鸣，愿你都能在这里拨开迷雾，照见最真实的自己。

浮生若梦，且听心音。

—— Astryx 官方团队"""
            
            announcement, error = NotificationService.create_announcement(
                title="欢迎来到你的灵魂栖息地",
                content=welcome_content,
                priority=100  # 高优先级
            )
            
            if announcement:
                logger.info("欢迎公告初始化成功")
                return True
            else:
                logger.error(f"欢迎公告初始化失败: {error}")
                return False
                
        except Exception as e:
            logger.error(f"初始化欢迎公告异常: {e}")
            return False
