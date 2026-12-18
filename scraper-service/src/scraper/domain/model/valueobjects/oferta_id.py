from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfertaId:
    """
    Identidad de la oferta en todo el sistema: ``sha1(url)[:24]``.
    Este servicio es quien la genera; storage-service la usa como clave de idempotencia.
    """

    value: str

    def __post_init__(self) -> None:
        if not self.value or len(self.value) > 64:
            raise ValueError("[OfertaId] value must have 1..64 characters")

    @classmethod
    def from_url(cls, url: str) -> OfertaId:
        return cls(hashlib.sha1(url.encode("utf-8")).hexdigest()[:24])
