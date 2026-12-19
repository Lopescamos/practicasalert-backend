from __future__ import annotations

from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

DEFAULT_KEYWORDS = [
    "python",
    "sql",
    "fastapi",
    "etl",
    "power bi",
    "data",
    "automatizacion",
    "airflow",
    "docker",
    "n8n",
]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    filter_keywords: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: list(DEFAULT_KEYWORDS)
    )
    filter_min_score: float = 0.55
    log_level: str = "INFO"

    @field_validator("filter_keywords", mode="before")
    @classmethod
    def _split_csv(cls, value):
        if isinstance(value, str):
            return [part.strip() for part in value.split(",") if part.strip()]
        return value
