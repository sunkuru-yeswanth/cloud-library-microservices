"""
API Gateway Configuration
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "API Gateway"
    SERVICE_PORT: int = 8000

    # Backend service URLs
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    DATA_SERVICE_URL: str = "http://localhost:8002"
    STORAGE_SERVICE_URL: str = "http://localhost:8003"

    # JWT (for local verification without calling auth service)
    JWT_SECRET_KEY: str = "your-super-secret-key-change-this"
    JWT_ALGORITHM: str = "HS256"

    DEBUG: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
