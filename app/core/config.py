import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pathlib import Path

# Locate and load .env
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

class Settings(BaseSettings):
    # External APIs
    NEWS_API_KEY: str
    OPENAI_API_KEY: str

    # AI configuration
    MODEL_NAME: str = "gpt-4o"
    MAX_TOKENS: int = 1000
    TEMPERATURE: float = 0.3

    # Runtime
    DEBUG: bool = False

    # Optional AI flags
    MEMORY_LOG_PATH: str = str(BASE_DIR / "logs" / "memory_log.jsonl")
    CREDIBILITY_DB_PATH: str = str(BASE_DIR / "logs" / "credibility_db.json")
    EVENT_LOG_PATH: str = str(BASE_DIR / "logs" / "impact_events.jsonl")

    # Optional Enhancements
    ENABLE_CREDIBILITY_TRACKER: bool = True
    ENABLE_MULTILINGUAL_ANALYSIS: bool = True
    ENABLE_EVENT_IMPACT_LOGGING: bool = True

    class Config:
        env_file = str(ENV_PATH)
        env_file_encoding = 'utf-8'

settings = Settings()

