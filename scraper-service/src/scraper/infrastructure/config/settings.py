from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    scraper_practicas_pe_url: str = "https://www.practicas.pe/trabajos-practicas"
    scraper_bumeran_url: str = "https://www.bumeran.com.pe/empleos-practicantes.html"
    scraper_user_agent: str = "PracticasAlertBot/0.1"
    scraper_timeout_seconds: float = 15.0
    log_level: str = "INFO"
