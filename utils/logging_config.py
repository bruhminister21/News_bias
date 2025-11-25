"""
Logging Configuration
Centralized logging setup for the Enhanced News Summary Backend.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logging(log_level="INFO"):
    """
    Configure application logging with both console and file output.
    
    Args:
        log_level (str): Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    # Ensure logs directory exists
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging format
    log_format = "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Get log level
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Configure root logger
    logging.basicConfig(
        level=numeric_level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            # Console output
            logging.StreamHandler(),
            # Daily log file
            logging.FileHandler(
                logs_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log",
                encoding='utf-8'
            )
        ]
    )
    
    # Configure specific loggers to reduce noise
    _configure_external_loggers()
    
    # Create application logger
    app_logger = logging.getLogger("news_backend")
    app_logger.info("Logging configured successfully")
    
    return app_logger


def _configure_external_loggers():
    """Configure external library loggers to reduce noise."""
    external_loggers = {
        "werkzeug": logging.WARNING,      # Flask development server
        "urllib3": logging.WARNING,       # HTTP library
        "requests": logging.WARNING,      # HTTP requests
        "newspaper": logging.ERROR,       # Newspaper3k library
    }
    
    for logger_name, level in external_loggers.items():
        logging.getLogger(logger_name).setLevel(level)


def get_logger(name):
    """
    Get a logger instance for a specific module.
    
    Args:
        name (str): Logger name (usually __name__)
        
    Returns:
        logging.Logger: Configured logger instance
    """
    return logging.getLogger(name)