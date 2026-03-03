"""
Configuration settings for TCPA Compliance API
"""

import os
from typing import Dict, Any


class Config:
    """Application configuration"""
    
    # API Settings
    API_TITLE = "TCPA Compliance API"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "TCPA quiet hours compliance checking for US phone numbers"
    
    # Server Settings
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    
    # Rate Limiting
    DEFAULT_RATE_LIMIT = int(os.getenv("DEFAULT_RATE_LIMIT", 100))  # requests per minute
    MAX_RATE_LIMIT = int(os.getenv("MAX_RATE_LIMIT", 1000))  # for production keys
    
    # Data Paths
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data")
    QUIET_HOURS_CSV = os.path.join(DATA_DIR, "quiet_hours.csv")
    ZIP_TIMEZONE_JSON = os.path.join(DATA_DIR, "zip_timezone.json")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # CORS Settings
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Dashboard Settings
    DASHBOARD_HOST = os.getenv("DASHBOARD_HOST", "0.0.0.0")
    DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", 8501))
    
    # API Keys (in production, use secure storage)
    # These are demo keys - replace with your own
    API_KEYS = {
        "demo_key_123": {
            "name": "Demo Key",
            "rate_limit": 100,
            "description": "Demo API key for testing"
        },
        "test_key_456": {
            "name": "Test Key", 
            "rate_limit": 50,
            "description": "Test API key with lower rate limit"
        },
        "beta_key_789": {
            "name": "Beta Key",
            "rate_limit": 200,
            "description": "Beta testing API key"
        },
        "prod_key_abc": {
            "name": "Production Key",
            "rate_limit": 1000,
            "description": "Production API key"
        }
    }
    
    # Quiet Hours Settings
    DEFAULT_TIMEZONE = "America/New_York"
    QUIET_HOURS_START_DEFAULT = "21:00"  # 9 PM
    QUIET_HOURS_END_DEFAULT = "08:00"   # 8 AM
    
    # Usage Tracking
    USAGE_RETENTION_DAYS = int(os.getenv("USAGE_RETENTION_DAYS", 30))
    MAX_RECENT_REQUESTS = 100
    
    # Performance Settings
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", 4))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
    
    @classmethod
    def get_api_key_info(cls, api_key: str) -> Dict[str, Any]:
        """Get API key information"""
        return cls.API_KEYS.get(api_key, {})
    
    @classmethod
    def is_valid_api_key(cls, api_key: str) -> bool:
        """Check if API key is valid"""
        return api_key in cls.API_KEYS
    
    @classmethod
    def get_rate_limit(cls, api_key: str) -> int:
        """Get rate limit for API key"""
        key_info = cls.get_api_key_info(api_key)
        return key_info.get("rate_limit", cls.DEFAULT_RATE_LIMIT)


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    DEFAULT_RATE_LIMIT = 200  # Higher limit for development


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    CORS_ORIGINS = ["https://yourdomain.com"]  # Restrict in production


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    DEFAULT_RATE_LIMIT = 1000  # Very high for testing
    API_KEYS = {
        "test_key": {
            "name": "Test Key",
            "rate_limit": 1000,
            "description": "Testing API key"
        }
    }


# Configuration mapping
CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": Config
}


def get_config(config_name: str = None) -> Config:
    """Get configuration by name"""
    if config_name is None:
        config_name = os.getenv("CONFIG", "default")
    
    return CONFIG_MAP.get(config_name, Config)()


# Global config instance
config = get_config()
