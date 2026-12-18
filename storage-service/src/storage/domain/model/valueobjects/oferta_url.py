from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfertaUrl:
    value: str

    def __post_init__(self) -> None:
        if not self.value or not self.value.startswith(("http://", "https://")):
            raise ValueError("[OfertaUrl] value must be an absolute http(s) URL")
        if len(self.value) > 1024:
            raise ValueError("[OfertaUrl] value must have at most 1024 characters")

    def __str__(self) -> str:
        return self.value
