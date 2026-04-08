from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List
import os
from pathlib import Path

# Get the absolute path to the .env file in the root directory
ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT_DIR / ".env"

class Settings(BaseSettings):
    APP_NAME: str = "AI Multi-Modal Chatbot"
    OPENAI_API_KEY: str = "missing_key"  # Default to prevent crash
    OPENAI_MODEL: str = "gpt-4o-mini"    # More affordable default
    GOOGLE_API_KEY: str = "missing_key"  # Gemini free tier option
    GEMINI_MODEL: str = "models/gemini-1.5-flash" # Use full model path
    MISTRAL_API_KEY: str = "missing_key"
    MISTRAL_MODEL: str = "mistral-medium-latest"
    MAX_FILE_SIZE_MB: int = 10
    UPLOAD_DIR: str = "uploads"
    ALLOWED_EXTENSIONS: List[str] = ["pdf", "docx", "txt", "jpg", "jpeg", "png", "mp4", "mov"]
    ENV: str = "development"
    DEBUG: bool = True
    
    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    @field_validator("OPENAI_API_KEY", "GOOGLE_API_KEY", mode="before")
    @classmethod
    def strip_keys(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip().replace('"', '').replace("'", "")
        return v

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding='utf-8',
        extra='ignore'
    )

settings = Settings()

# Ensure upload directory exists
if not os.path.exists(settings.UPLOAD_DIR):
    os.makedirs(settings.UPLOAD_DIR)
