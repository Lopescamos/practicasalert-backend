from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class NuevaOfertaData:
    """Datos crudos de una oferta tal como llega de n8n (ya filtrada y con score)."""

    id: str
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: str
    descripcion: str
    fuente: str
    score: float | None


@dataclass(frozen=True, slots=True)
class RegisterOfertasCommand:
    ofertas: tuple[NuevaOfertaData, ...]
