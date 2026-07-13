import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/financeflow_ai"
    DATABASE_SQLITE_URL: str = "sqlite:///./financeflow_ai.db"

    # JWT — set a real value via .env; this default is intentionally not a usable secret.
    SECRET_KEY: str = "change-me-to-a-random-secret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Uploads
    UPLOAD_DIR: str = "./uploads"

    # Sarvam AI — set a real value via .env
    SARVAM_API_KEY: str = "sk_b1y2x0a8_wx6qUWlyvmgUcgK4cdyx3Q1k"
    SARVAM_MODEL: str = "sarvam-30b"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)