"""Настройки сервера. Значения берутся из переменных окружения или файла .env (префикс NOTES_)."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NOTES_", env_file=".env", extra="ignore")

    storage_dir: Path = Path("storage")
    max_upload_mb: int = 15
    max_pages: int = 30
    ocr_engine: str = "stub"


def get_settings() -> Settings:
    return Settings()
