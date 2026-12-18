from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from storage.domain.model.valueobjects.estado_pipeline import EstadoPipeline


@dataclass(frozen=True, slots=True)
class DashboardKpis:
    """Read model con los KPIs operativos del pipeline."""

    total_ofertas: int
    nuevas_hoy: int
    tasa_filtrado: float
    latencia_media_horas: float
    score_promedio: float
    ultima_ejecucion: datetime | None
    estado_pipeline: EstadoPipeline
