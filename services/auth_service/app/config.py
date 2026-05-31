"""
Auth Service Configuration
==========================
Loads environment variables and provides typed settings.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Pydantic will automatically read from .env file or
    environment variables (env vars take priority).
    """

    # Database (SQLite for local dev - no PostgreSQL needed!)
    DATABASE_URL: str = "sqlite:///./auth_service.db"
    # ┌─────────────────────────────────────────────────────────────────────┐
    # │ POSTGRESQL SWITCH: Replace the above line with:                     │
    # │                                                                     │
    # │ DATABASE_URL: str = "postgresql://username:password@localhost:5432/auth_db"
    # │                                                                     │
    # │ Steps:                                                              │
    # │ 1. Install PostgreSQL on your system                                │
    # │ 2. Create database: CREATE DATABASE auth_db;                        │
    # │ 3. Create user: CREATE USER username WITH PASSWORD 'password';      │
    # │ 4. Grant access: GRANT ALL ON DATABASE auth_db TO username;         │
    # │ 5. pip install psycopg2-binary  (PostgreSQL driver for Python)      │
    # │ 6. Delete auth_service.db file (SQLite file no longer needed)       │
    # │ 7. Restart the service - tables auto-create on first run            │
    # └─────────────────────────────────────────────────────────────────────┘

    # JWT Settings
    JWT_SECRET_KEY: str = "your-super-secret-key-change-this"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Service Info
    SERVICE_NAME: str = "Auth Service"
    SERVICE_PORT: int = 8001
    DEBUG: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
