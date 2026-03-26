from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """
    应用配置类
    
    所有配置项都可通过环境变量覆盖
    """
    model_config = SettingsConfigDict(env_file=".env")
    
    database_url: str = "postgresql://user:pass@localhost/logincore"
    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    rate_limit_requests: int = 100
    rate_limit_period: int = 60
    
    password_min_length: int = 8
    password_require_uppercase: bool = True
    password_require_lowercase: bool = True
    password_require_digit: bool = True
    password_require_special: bool = True
    password_special_chars: str = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    login_max_failed_attempts: int = 5
    login_lock_duration_hours: int = 1
    
    log_level: str = "INFO"
    debug_mode: bool = False
    api_version: str = "1.0.0"
    api_title: str = "Login Core API"
    api_description: str = "User authentication and management API"
    cors_origins: list = ["*"]
    
    database_pool_size: int = 20
    database_max_overflow: int = 10
    database_pool_timeout: int = 30
    database_echo: bool = False


@lru_cache()
def get_settings() -> Settings:
    """
    获取配置单例
    
    Returns:
        Settings: 配置对象
    """
    return Settings()
