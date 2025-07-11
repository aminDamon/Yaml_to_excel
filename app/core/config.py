from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    app_name: str = "AI-Ready Excel Exporter"
    debug: bool = False
    secret_key: str = "your-secret-key-here"
    
    # Database
    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/fastapi_db"
    
    # Redis
    redis_url: str = "redis://redis:6379/0"
    redis_host: str = "redis"
    redis_port: int = 6379
    
    # Celery
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"
    
    # Logging
    log_level: str = "INFO"
    sentry_dsn: Optional[str] = None
    
    # Monitoring
    prometheus_multiproc_dir: str = "/tmp"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings() 