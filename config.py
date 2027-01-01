"""One place for every setting. Values come from .env, with safe defaults."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "CareerFlow"
    app_env: str = "development"
    database_url: str = "sqlite:///data/careerflow.db"
    sql_echo: bool = False
    demo_mode: bool = False  # true only for the public demo


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()
