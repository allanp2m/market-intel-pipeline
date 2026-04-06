"""Application configuration using pydantic-settings."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "Financial Market Intelligence Platform"
    app_env: str = "development"
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/market_intel"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # OpenAI
    openai_api_key: str = ""
    embedding_model: str = "text-embedding-3-large"
    llm_model: str = "gpt-4"

    # News API
    news_api_key: str = ""
    news_api_url: str = "https://newsapi.org/v2/everything"

    # RAG
    rag_top_k: int = 5


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
