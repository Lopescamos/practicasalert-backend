from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PipelineRunRegisteredEvent:
    run_id: str
    estado: str
    ofertas_nuevas: int
    fecha_ejecucion: datetime
