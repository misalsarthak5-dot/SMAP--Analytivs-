"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from typing import Optional

_backend_env = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))

try:
    from dotenv import load_dotenv
    if os.path.exists(_backend_env):
        load_dotenv(_backend_env)
    load_dotenv()
except ImportError:
    pass

try:
    from pydantic_settings import BaseSettings

    class Settings(BaseSettings):
        """Settings sourced from .env file or environment."""
        YOUTUBE_API_KEY: Optional[str] = None
        TELEGRAM_API_ID: Optional[str] = None
        TELEGRAM_API_HASH: Optional[str] = None
        ALLOW_MOCK: bool = False

        class Config:
            env_file = (_backend_env, ".env")
            env_file_encoding = "utf-8"

    settings = Settings()

except ImportError:
    try:
        from pydantic import BaseSettings

        class Settings(BaseSettings):
            YOUTUBE_API_KEY: Optional[str] = os.getenv("YOUTUBE_API_KEY")
            TELEGRAM_API_ID: Optional[str] = os.getenv("TELEGRAM_API_ID")
            TELEGRAM_API_HASH: Optional[str] = os.getenv("TELEGRAM_API_HASH")
            ALLOW_MOCK: bool = os.getenv("ALLOW_MOCK", "false").lower() in ("true", "1", "yes")

            class Config:
                env_file = (_backend_env, ".env")
                env_file_encoding = "utf-8"

        settings = Settings()
    except ImportError:
        class Settings:
            def __init__(self):
                self.YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
                self.TELEGRAM_API_ID = os.getenv("TELEGRAM_API_ID")
                self.TELEGRAM_API_HASH = os.getenv("TELEGRAM_API_HASH")
                self.ALLOW_MOCK = os.getenv("ALLOW_MOCK", "false").lower() in ("true", "1", "yes")

        settings = Settings()

