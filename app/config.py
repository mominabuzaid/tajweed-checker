"""
Application Configuration
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # MongoDB Configuration
    MONGODB_URI: str
    DATABASE_NAME: str

    # JWT Configuration
    JWT_SECRET_KEY: str
    JWT_REFRESH_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 15

    # Firebase Configuration
    FIREBASE_CREDENTIALS_PATH: str

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Upload Configuration
    UPLOAD_DIR: str = "./uploads"
    MAX_AUDIO_SIZE_MB: int = 10
    ALLOWED_AUDIO_FORMATS: str = "wav,mp3,m4a"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def allowed_formats_list(self) -> List[str]:
        return self.ALLOWED_AUDIO_FORMATS.split(",")

    @property
    def max_audio_size_bytes(self) -> int:
        return self.MAX_AUDIO_SIZE_MB * 1024 * 1024


# Global settings instance
settings = Settings()
