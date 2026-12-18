from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class OfertaRegisteredEvent:
    oferta_id: str
    fuente: str
    score: float | None
    fecha_deteccion: datetime
