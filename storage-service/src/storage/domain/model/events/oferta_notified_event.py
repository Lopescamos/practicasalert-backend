from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class OfertaNotifiedEvent:
    oferta_id: str
    fecha_notificacion: datetime
    reenvio: bool
