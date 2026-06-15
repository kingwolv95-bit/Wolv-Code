try:
    # pydantic v2 separates BaseSettings into pydantic-settings
    from pydantic_settings import BaseSettings
except Exception:
    from pydantic import BaseSettings
from typing import Optional
import os
import warnings


class Settings(BaseSettings):
    # All models/providers/paths should be configured via environment or .env
    SUPERVISOR_MODEL: Optional[str] = None
    CHAT_MODEL: Optional[str] = None
    CODER_MODEL: Optional[str] = None
    REVIEWER_MODEL: Optional[str] = None
    VALIDATOR_MODEL: Optional[str] = None
    EMBEDDING_MODEL: Optional[str] = None
    OLLAMA_BASE_URL: Optional[str] = None
    DATA_PATH: Optional[str] = None

    class Config:
        env_file = ".env"


settings = Settings()

# Quick runtime checks to warn about missing critical configuration.
_critical = []
if not settings.DATA_PATH:
    _critical.append("DATA_PATH")
if not settings.EMBEDDING_MODEL:
    _critical.append("EMBEDDING_MODEL")
if not settings.CHAT_MODEL:
    _critical.append("CHAT_MODEL")
if _critical:
    warnings.warn(
        f"Missing critical settings: {', '.join(_critical)}. Please set them in .env or environment variables."
    )

# Ensure DATA_PATH exists
if settings.DATA_PATH:
    os.makedirs(settings.DATA_PATH, exist_ok=True)
