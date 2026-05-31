"""
Storage Service Configuration
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AWS Configuration
    AWS_ACCESS_KEY_ID: str = "your_access_key"
    AWS_SECRET_ACCESS_KEY: str = "your_secret_key"
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "cloud-library-storage"
    S3_JSON_BUCKET_NAME: str = "cloud-library-json-data"

    # Lambda
    LAMBDA_FILE_PROCESSOR_ARN: str = ""
    LAMBDA_DATA_TRANSFORMER_ARN: str = ""

    # Service
    AUTH_SERVICE_URL: str = "http://localhost:8001"
    SERVICE_NAME: str = "Storage Service"
    SERVICE_PORT: int = 8003
    DEBUG: bool = True

    # File upload limits
    MAX_FILE_SIZE_MB: int = 50

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
