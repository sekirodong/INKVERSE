from flask import Blueprint, jsonify
from sqlalchemy import text
from app.extensions import db, redis_client
from app.repositories.conversation_repository import ConversationRepository
import logging
import time

logger = logging.getLogger(__name__)

status_bp = Blueprint("status", __name__, url_prefix="/api")


@status_bp.route("/health", methods=["GET"])
def health():
    """
    Enhanced health check endpoint that returns Redis and database status,
    along with active conversation count and detailed connection information.
    Requirements: 12.1
    """
    start_time = time.time()
    
    health_data = {
        "status": "ok",
        "redis": {"status": "unknown", "error": None, "connected": False},
        "database": {"status": "unknown", "error": None, "connected": False},
        "active_conversations": 0,
        "timestamp": time.time(),
        "response_time_ms": 0
    }
    
    # Check Redis status
    try:
        if redis_client is not None:
            redis_client.ping()
            health_data["redis"]["status"] = "ok"
            health_data["redis"]["connected"] = True
            logger.debug("Redis health check: OK")
        else:
            health_data["redis"]["status"] = "unavailable"
            health_data["redis"]["error"] = "Redis client not initialized"
            logger.warning("Redis health check: unavailable (client not initialized)")
    except Exception as e:
        health_data["redis"]["status"] = "error"
        health_data["redis"]["error"] = str(e)
        logger.error(f"Redis health check failed: {e}", exc_info=True)
    
    # Check Database status
    try:
        db.session.execute(text("SELECT 1"))
        health_data["database"]["status"] = "ok"
        health_data["database"]["connected"] = True
        logger.debug("Database health check: OK")
    except Exception as e:
        health_data["database"]["status"] = "error"
        health_data["database"]["error"] = str(e)
        health_data["status"] = "degraded"
        logger.error(f"Database health check failed: {e}", exc_info=True)
    
    # Get active conversation count (only if database is ok)
    if health_data["database"]["status"] == "ok":
        try:
            active_count = ConversationRepository.get_active_conversation_count()
            health_data["active_conversations"] = active_count
            logger.debug(f"Active conversations: {active_count}")
        except Exception as e:
            logger.error(f"Failed to get active conversation count: {e}", exc_info=True)
            health_data["active_conversations"] = None
    
    # Update overall status
    if health_data["database"]["status"] == "error":
        health_data["status"] = "error"
    elif health_data["redis"]["status"] in ["error", "unavailable"]:
        health_data["status"] = "degraded"
    
    # Calculate response time
    elapsed_time = time.time() - start_time
    health_data["response_time_ms"] = round(elapsed_time * 1000, 2)
    
    # Log performance
    logger.info(f"Health check completed in {elapsed_time:.3f}s - Status: {health_data['status']}")
    
    # Return appropriate HTTP status code
    http_status = 200
    if health_data["status"] == "error":
        http_status = 503
    elif health_data["status"] == "degraded":
        http_status = 200  # Still operational, just degraded
    
    return jsonify(health_data), http_status


@status_bp.route("/status", methods=["GET"])
def status():
    """Legacy status endpoint for backward compatibility."""
    from app.utils.response import make_success_response
    return make_success_response(data={"status": "ok"})


@status_bp.route("/metrics", methods=["GET"])
def metrics():
    """
    Performance metrics endpoint that returns database connection pool status,
    Redis memory usage, and other system metrics.
    Requirements: 12.3
    """
    start_time = time.time()
    
    metrics_data = {
        "timestamp": time.time(),
        "database": {},
        "redis": {},
        "application": {},
        "response_time_ms": 0
    }
    
    # Database connection pool metrics
    try:
        engine = db.engine
        pool = engine.pool
        
        metrics_data["database"] = {
            "pool_size": pool.size(),
            "checked_in_connections": pool.checkedin(),
            "checked_out_connections": pool.checkedout(),
            "overflow_connections": pool.overflow(),
            "total_connections": pool.checkedin() + pool.checkedout(),
            "status": "ok"
        }
        logger.debug(f"Database pool metrics: {metrics_data['database']}")
    except Exception as e:
        metrics_data["database"] = {
            "status": "error",
            "error": str(e)
        }
        logger.error(f"Failed to get database pool metrics: {e}", exc_info=True)
    
    # Redis memory and connection metrics
    try:
        if redis_client is not None:
            info = redis_client.info()
            memory_info = redis_client.info('memory')
            stats_info = redis_client.info('stats')
            
            metrics_data["redis"] = {
                "connected_clients": info.get('connected_clients', 0),
                "used_memory_human": memory_info.get('used_memory_human', 'unknown'),
                "used_memory_bytes": memory_info.get('used_memory', 0),
                "used_memory_peak_human": memory_info.get('used_memory_peak_human', 'unknown'),
                "total_commands_processed": stats_info.get('total_commands_processed', 0),
                "keyspace_hits": stats_info.get('keyspace_hits', 0),
                "keyspace_misses": stats_info.get('keyspace_misses', 0),
                "status": "ok"
            }
            
            # Calculate hit rate
            hits = stats_info.get('keyspace_hits', 0)
            misses = stats_info.get('keyspace_misses', 0)
            total = hits + misses
            if total > 0:
                metrics_data["redis"]["hit_rate_percent"] = round((hits / total) * 100, 2)
            else:
                metrics_data["redis"]["hit_rate_percent"] = 0
            
            logger.debug(f"Redis metrics: {metrics_data['redis']}")
        else:
            metrics_data["redis"] = {
                "status": "unavailable",
                "error": "Redis client not initialized"
            }
    except Exception as e:
        metrics_data["redis"] = {
            "status": "error",
            "error": str(e)
        }
        logger.error(f"Failed to get Redis metrics: {e}", exc_info=True)
    
    # Application metrics
    try:
        from app.repositories.conversation_repository import ConversationRepository
        from app.models.message import Message
        
        active_conversations = ConversationRepository.get_active_conversation_count()
        total_messages = db.session.query(Message).count()
        
        metrics_data["application"] = {
            "active_conversations": active_conversations,
            "total_messages": total_messages,
            "status": "ok"
        }
        logger.debug(f"Application metrics: {metrics_data['application']}")
    except Exception as e:
        metrics_data["application"] = {
            "status": "error",
            "error": str(e)
        }
        logger.error(f"Failed to get application metrics: {e}", exc_info=True)
    
    # Calculate response time
    elapsed_time = time.time() - start_time
    metrics_data["response_time_ms"] = round(elapsed_time * 1000, 2)
    
    logger.info(f"Metrics endpoint completed in {elapsed_time:.3f}s")
    
    return jsonify(metrics_data), 200
