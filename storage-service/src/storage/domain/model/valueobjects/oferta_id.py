from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfertaId:
    """
    Identidad de una oferta: ``sha1(url)[:24]``. La genera scraper-service y es
    la clave de idempotencia de todo el pipeline (ver ``docs/one-pager.md``).
    """

    value: str

    def __post_init__(self) -> None:
        if not isinstance(self.value, str) or not self.value.strip():
            raise ValueError("[OfertaId] value cannot be empty")
        if len(self.value) > 64:
            raise ValueError("[OfertaId] value must have at most 64 characters")

    @classmethod
    def from_url(cls, url: str) -> OfertaId:
        return cls(hashlib.sha1(url.encode("utf-8")).hexdigest()[:24])

    def __str__(self) -> str:
        return self.value
