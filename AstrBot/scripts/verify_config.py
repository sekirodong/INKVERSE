#!/usr/bin/env python3
"""
Configuration Verification Script

This script verifies that all required configuration is properly set up
for the conversation memory system.
"""

import os
import sys
from typing import List, Tuple


def check_env_var(name: str, required: bool = True) -> Tuple[bool, str]:
    """Check if an environment variable is set."""
    value = os.getenv(name)
    if value:
        # Mask sensitive values
        if any(secret in name.lower() for secret in ['secret', 'password', 'key']):
            display_value = f"{value[:4]}...{value[-4:]}" if len(value) > 8 else "***"
        else:
            display_value = value
        return True, f"✓ {name}={display_value}"
    else:
        if required:
            return False, f"✗ {name} is not set (REQUIRED)"
        else:
            return True, f"○ {name} is not set (optional)"


def check_redis_connection() -> Tuple[bool, str]:
    """Check Redis connection."""
    try:
        import redis
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        client = redis.from_url(redis_url, socket_connect_timeout=5)
        client.ping()
        return True, f"✓ Redis connection successful ({redis_url})"
    except ImportError:
        return False, "✗ Redis package not installed (run: pip install redis)"
    except Exception as e:
        return False, f"✗ Redis connection failed: {e}"


def check_database_connection() -> Tuple[bool, str]:
    """Check database connection."""
    try:
        from sqlalchemy import create_engine
        db_url = os.getenv("DATABASE_URL", "sqlite:///instance/data.db")
        # Mask password in display
        display_url = db_url
        if '@' in db_url and ':' in db_url:
            parts = db_url.split('@')
            if ':' in parts[0]:
                user_pass = parts[0].split(':')
                display_url = f"{user_pass[0]}:***@{parts[1]}"
        
        from sqlalchemy import text
        engine = create_engine(db_url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, f"✓ Database connection successful ({display_url})"
    except ImportError:
        return False, "✗ SQLAlchemy not installed (run: pip install sqlalchemy)"
    except Exception as e:
        return False, f"✗ Database connection failed: {e}"


def check_file_exists(path: str) -> Tuple[bool, str]:
    """Check if a file exists."""
    if os.path.exists(path):
        return True, f"✓ {path} exists"
    else:
        return False, f"✗ {path} not found"


def main():
    """Run all configuration checks."""
    print("=" * 70)
    print("Configuration Verification for Conversation Memory System")
    print("=" * 70)
    print()
    
    all_checks_passed = True
    
    # Check required environment variables
    print("📋 Required Environment Variables:")
    print("-" * 70)
    required_vars = [
        ("DATABASE_URL", True),
        ("REDIS_URL", True),
    ]
    
    for var_name, required in required_vars:
        passed, message = check_env_var(var_name, required)
        print(f"  {message}")
        if not passed:
            all_checks_passed = False
    print()
    
    # Check optional environment variables
    print("⚙️  Optional Environment Variables:")
    print("-" * 70)
    optional_vars = [
        ("REDIS_CACHE_TTL", False),
        ("REDIS_MAX_CONNECTIONS", False),
        ("CONVERSATION_CONTEXT_WINDOW", False),
        ("CONVERSATION_MAX_HISTORY", False),
        ("CONVERSATION_MAX_MESSAGE_LENGTH", False),
        ("WE_COM_CORP_ID", False),
        ("WE_COM_CORP_SECRET", False),
        ("WE_COM_AGENT_ID", False),
        ("SECRET_KEY", False),
        ("FLASK_DEBUG", False),
    ]
    
    for var_name, required in optional_vars:
        passed, message = check_env_var(var_name, required)
        print(f"  {message}")
    print()
    
    # Check connections
    print("🔌 Connection Tests:")
    print("-" * 70)
    
    redis_passed, redis_msg = check_redis_connection()
    print(f"  {redis_msg}")
    if not redis_passed:
        print("    Note: System will fall back to database-only mode")
    
    db_passed, db_msg = check_database_connection()
    print(f"  {db_msg}")
    if not db_passed:
        all_checks_passed = False
    print()
    
    # Check required files
    print("📁 Required Files:")
    print("-" * 70)
    required_files = [
        "requirements.txt",
        "app/config.py",
        "app/__init__.py",
        "docker-compose.yml",
        ".env.example",
    ]
    
    for file_path in required_files:
        passed, message = check_file_exists(file_path)
        print(f"  {message}")
        if not passed:
            all_checks_passed = False
    print()
    
    # Check documentation
    print("📚 Documentation:")
    print("-" * 70)
    doc_files = [
        "docs/CONFIGURATION.md",
        "docs/QUICK_START.md",
        "docs/ENVIRONMENT_VARIABLES.md",
    ]
    
    for file_path in doc_files:
        passed, message = check_file_exists(file_path)
        print(f"  {message}")
    print()
    
    # Final summary
    print("=" * 70)
    if all_checks_passed:
        print("✅ All critical checks passed! System is ready to run.")
        print()
        print("Next steps:")
        print("  1. Run database migrations: flask db upgrade")
        print("  2. Start the application: flask run")
        print("  3. Start Celery worker: celery -A celery_worker.celery worker")
        print("  4. Check health: curl http://localhost:5000/health")
        return 0
    else:
        print("❌ Some critical checks failed. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("  - Copy .env.example to .env and configure values")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Start Redis: redis-server (or docker-compose up redis)")
        print("  - Start PostgreSQL: pg_ctl start (or docker-compose up db)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
