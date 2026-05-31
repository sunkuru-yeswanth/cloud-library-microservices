"""
Data Service Configuration
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./data_service.db"
    # ┌─────────────────────────────────────────────────────────────────────┐
    # │ POSTGRESQL SWITCH: Replace the above line with:                     │
    # │                                                                     │
    # │ DATABASE_URL: str = "postgresql://username:password@localhost:5432/data_db"
    # │                                                                     │
    # │ Steps:                                                              │
    # │ 1. Install PostgreSQL on your system                                │
    # │ 2. Create database: CREATE DATABASE data_db;                        │
    # │ 3. Create user: CREATE USER username WITH PASSWORD 'password';      │
    # │ 4. Grant access: GRANT ALL ON DATABASE data_db TO username;         │
    # │ 5. pip install psycopg2-binary  (PostgreSQL driver for Python)      │
    # │ 6. Delete data_service.db file (SQLite file no longer needed)       │
    # │ 7. Restart the service - tables auto-create on first run            │
    # └─────────────────────────────────────────────────────────────────────┘
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    SERVICE_NAME: str = "Data Service"
    SERVICE_PORT: int = 8002
    DEBUG: bool = True

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
