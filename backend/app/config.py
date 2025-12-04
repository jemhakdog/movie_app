import os
from pydantic_settings import BaseSettings
from pydantic import PostgresDsn, AnyHttpUrl
from typing import List, Optional

class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # Database Configuration
    DATABASE_URL: str
    SYNC_DATABASE_URL: str

    # JWT Configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Security Configuration
    CORS_ORIGINS: List[str] = ["http://localhost", "http://localhost:8000", "http://localhost:3000"]
    CORS_METHODS: List[str] = ["GET", "POST", "PUT", "PATCH", "DELETE"]
    CORS_HEADERS: List[str] = ["*"]

    # Media Configuration
    MEDIA_STORAGE_PATH: str = "./media"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB

    # Logging Configuration
    LOG_LEVEL: str = "info"
    LOG_FILE: str = "app.log"

    # TMDB Configuration
    TMDB_API_KEY: Optional[str] = None
    TMDB_API_URL: str = "https://api.themoviedb.org/3"

    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    class Config:
        import os
        env_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
        env_file_encoding = "utf-8"

settings = Settings()