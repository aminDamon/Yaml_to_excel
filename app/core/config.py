from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    app_name: str = "AI-Ready Excel Exporter"
    debug: bool = False
    secret_key: str = "CHANGE_THIS_IN_PRODUCTION"
    
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/fastapi_db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_host: str = "localhost"
    redis_port: int = 6379
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Logging
    log_level: str = "INFO"
    sentry_dsn: Optional[str] = None
    
    # Monitoring
    prometheus_multiproc_dir: str = "/tmp"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings() 