from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
import redis
from typing import Optional

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

# Redis client instance (will be initialized in create_app)
# Use a mutable container to allow updates from create_app
class RedisClient:
    client: Optional[redis.Redis] = None

redis_client_container = RedisClient()

# For backward compatibility, provide a function to get the client
def get_redis_client() -> Optional[redis.Redis]:
    return redis_client_container.client

# Also provide direct access (will be set in create_app)
redis_client: Optional[redis.Redis] = None
