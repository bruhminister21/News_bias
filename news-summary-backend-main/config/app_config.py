"""
Application Configuration
Centralized configuration management for the Enhanced News Summary Backend.
"""

import os


class Config:
    """
    Main configuration class with all application settings.
    Environment variables override default values where applicable.
    """
    
    # Application Info
    APP_NAME = "Enhanced News Summary Backend"
    APP_VERSION = "2.0"
    DEBUG = True
    
    # API Configuration
    JSON_AS_ASCII = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max request size
    
    # Processing Limits
    SENTIMENT_BATCH_LIMIT = 20
    CREDIBILITY_BATCH_LIMIT = 10
    COMPARISON_SOURCES_LIMIT = 10
    DEFAULT_SUMMARY_SENTENCES = 3
    MIN_ARTICLE_LENGTH = 100
    
    # External Requests
    USER_AGENT = "Enhanced-News-Backend/2.0"
    REQUEST_TIMEOUT = 30  # seconds
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FORMAT = "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s"
    LOG_FILE = "logs/app.log"
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    
    # RSS and Updates
    RSS_UPDATE_INTERVAL = int(os.environ.get('RSS_UPDATE_INTERVAL', 3600))  # 1 hour
    MAX_ARTICLES_PER_SOURCE = 50
    
    # Database Configuration
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Use relative path for simplicity
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///instance/news_analysis.db')


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8MB in production
    REQUEST_TIMEOUT = 15  # Shorter timeout
    SECRET_KEY = os.environ.get('SECRET_KEY')  # Must be set in production


class TestingConfig(Config):
    """Testing environment configuration."""
    TESTING = True
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    SENTIMENT_BATCH_LIMIT = 5  # Lower limits for testing
    CREDIBILITY_BATCH_LIMIT = 3


def get_config():
    """
    Get the appropriate configuration based on the environment.
    
    Returns:
        Config class: The configuration class for the current environment
    """
    env = os.environ.get('FLASK_ENV', 'development').lower()
    
    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    return config_map.get(env, DevelopmentConfig)