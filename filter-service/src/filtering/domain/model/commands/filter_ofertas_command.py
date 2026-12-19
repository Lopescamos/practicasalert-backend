from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class OfertaCandidataData:
    id: str
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: str
    descripcion: str
    fuente: str


@dataclass(frozen=True, slots=True)
class FilterOfertasCommand:
    """``keywords``/``min_score`` permiten experimentar sin tocar el .env."""

    ofertas: tuple[OfertaCandidataData, ...]
    keywords: tuple[str, ...] | None = None
    min_score: float | None = None
