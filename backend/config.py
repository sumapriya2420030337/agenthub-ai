from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    # ----------------------------
    # Application
    # ----------------------------
    APP_NAME: str = "AgentHub AI"
    APP_VERSION: str = "1.0.0"
    APP_NAME: str = "AgentHub AI"
    APP_VERSION: str = "1.0.0"

    DEBUG: bool = True

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ----------------------------
    # Database (Backend B)
    # ----------------------------
    DATABASE_URL: str = "sqlite:///./agenthub.db"

    # ----------------------------
    # Registry Service
    # ----------------------------
    REGISTRY_BASE_URL: str = "http://localhost:8000"

    # ----------------------------
    # AI (Backend A)
    # ----------------------------
    GROQ_API_KEY: str = Field(default="")
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # If Backend A later switches to Gemini,
    # these are already available.
    GEMINI_API_KEY: str = Field(default="")
    GEMINI_MODEL: str = "gemini-2.5-flash"

    # ----------------------------
    # Networking
    # ----------------------------
    # AI
    GROQ_API_KEY: str = Field(default="")
    GROQ_MODEL: str = "openai/gpt-oss-120b"

    # Backend B Registry API
    REGISTRY_BASE_URL: str = "http://localhost:8001"

    # Networking
    REQUEST_TIMEOUT: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()