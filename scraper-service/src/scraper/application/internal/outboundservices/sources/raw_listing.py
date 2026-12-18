from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class RawListing:
    """DTO plano que devuelve cada fuente. Todavía no es dominio: puede venir incompleto."""

    titulo: str
    empresa: str
    url: str
    fecha_publicacion: datetime | None = None
    descripcion: str = ""
