from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class RegisterPipelineRunCommand:
    id: str
    fecha_ejecucion: datetime
    ofertas_scrapeadas: int
    ofertas_filtradas: int
    ofertas_nuevas: int
    duracion_segundos: float
    estado: str
