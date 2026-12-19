from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class DashboardKpisResource(BaseModel):
    total_ofertas: int
    nuevas_hoy: int
    tasa_filtrado: float
    latencia_media_horas: float
    score_promedio: float
    ultima_ejecucion: datetime | None
    estado_pipeline: Literal["ok", "warning", "error"]
