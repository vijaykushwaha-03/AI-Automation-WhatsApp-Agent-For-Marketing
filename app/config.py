import os
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # WhatsApp Credentials
    WHATSAPP_TOKEN: str = ""
    WHATSAPP_PHONE_ID: str = ""
    
    # Gemini Credentials
    GEMINI_API_KEY: str = ""
    
    # App Settings
    DEFAULT_COUNTRY_CODE: str = "91"
    TEMP_FILE_DIR: str = "temp"
    MAX_UPLOAD_SIZE_MB: int = 100
    MESSAGE_RATE_LIMIT_SECONDS: float = 1.0
    
    # API Settings
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8000
    API_URL: str = "http://127.0.0.1:8000"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

@lru_cache()
def get_settings():
    return Settings()

# Create temp directory if it doesn't exist
settings = get_settings()
os.makedirs(settings.TEMP_FILE_DIR, exist_ok=True)
