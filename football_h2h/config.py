"""Application configuration settings."""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # API Settings
    football_data_api_key: Optional[str] = None
    api_football_key: Optional[str] = None

    # HTTP Network Settings
    default_timeout: float = 15.0
    max_retries: int = 3
    retry_backoff_factor: float = 2.0
    default_user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0.0.0 Safari/537.36"
    )

    # Playwright Settings
    headless_browser: bool = True
    browser_timeout: int = 30000

    # Default Export directory
    export_dir: str = "exports"
    diagnostics_dir: str = "diagnostics"


settings = Settings()
