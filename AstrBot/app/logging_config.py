"""
Logging configuration for the application.
Ensures proper log levels and formatting across all modules.
Requirements: 12.3
"""
import logging
import sys
import os
import time
from functools import wraps


def configure_logging(app=None):
    """
    Configure application-wide logging with appropriate levels and formatting.
    
    Args:
        app: Flask application instance (optional)
    """
    # Get log level from environment or default to INFO
    log_level_str = os.getenv('LOG_LEVEL', 'INFO').upper()
    log_level = getattr(logging, log_level_str, logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Add console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Set specific log levels for third-party libraries
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
    logging.getLogger('celery').setLevel(logging.INFO)
    
    # Set application loggers to appropriate levels
    logging.getLogger('app').setLevel(log_level)
    
    if app:
        app.logger.setLevel(log_level)
        app.logger.info(f"Logging configured with level: {log_level_str}")
    
    logging.info(f"Logging system initialized with level: {log_level_str}")


def get_logger(name):
    """
    Get a logger instance with the given name.
    
    Args:
        name: Logger name (typically __name__)
    
    Returns:
        logging.Logger: Configured logger instance
    """
    return logging.getLogger(name)


def log_execution_time(logger=None, level=logging.INFO):
    """
    Decorator to log the execution time of a function.
    
    Args:
        logger: Logger instance to use (if None, uses function's module logger)
        level: Log level to use (default: INFO)
    
    Usage:
        @log_execution_time()
        def my_function():
            pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get logger
            func_logger = logger or logging.getLogger(func.__module__)
            
            # Record start time
            start_time = time.time()
            
            try:
                # Execute function
                result = func(*args, **kwargs)
                
                # Calculate execution time
                elapsed_time = time.time() - start_time
                
                # Log execution time
                func_logger.log(
                    level,
                    f"{func.__name__} completed in {elapsed_time:.3f}s"
                )
                
                return result
            except Exception as e:
                # Log execution time even on error
                elapsed_time = time.time() - start_time
                func_logger.error(
                    f"{func.__name__} failed after {elapsed_time:.3f}s: {e}",
                    exc_info=True
                )
                raise
        
        return wrapper
    return decorator

