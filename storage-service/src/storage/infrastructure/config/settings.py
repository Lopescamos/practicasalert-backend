from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg://practicas:practicas@localhost:5432/practicas_alert"
    log_level: str = "INFO"
    auto_create_schema: bool = False
    """Solo para tests/desarrollo con SQLite. En PostgreSQL el esquema lo crea Alembic."""
