from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ScrapeCompletedEvent:
    total_ofertas: int
    por_fuente: dict[str, int]
    fuentes_fallidas: dict[str, str]
    completed_at: datetime
