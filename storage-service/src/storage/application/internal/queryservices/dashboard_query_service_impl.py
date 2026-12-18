from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

from storage.domain.model.queries.get_dashboard_kpis_query import GetDashboardKpisQuery
from storage.domain.model.valueobjects.dashboard_kpis import DashboardKpis
from storage.domain.repositories.oferta_repository import OfertaRepository
from storage.domain.repositories.pipeline_run_repository import PipelineRunRepository
from storage.domain.services.pipeline_health_policy import PipelineHealthPolicy
from storage.kernel.time import utc_now

LATENCY_SAMPLE = 100


class DashboardQueryServiceImpl:
    def __init__(
        self,
        session_factory: Any,
        oferta_repository_builder: Callable[[Any], OfertaRepository],
        run_repository_builder: Callable[[Any], PipelineRunRepository],
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._session_factory = session_factory
        self._oferta_repository_builder = oferta_repository_builder
        self._run_repository_builder = run_repository_builder
        self._clock = clock

    async def get_kpis(self, query: GetDashboardKpisQuery) -> DashboardKpis:
        now = self._clock()
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        async with self._session_factory() as session:
            ofertas = self._oferta_repository_builder(session)
            runs = self._run_repository_builder(session)
            total = await ofertas.count_all()
            nuevas_hoy = await ofertas.count_detected_since(start_of_day)
            recientes = await ofertas.find_most_recent(LATENCY_SAMPLE)
            score_avg = await ofertas.average_score()
            last_run = await runs.find_last()

        latencia = sum(o.latency_hours() for o in recientes) / len(recientes) if recientes else 0.0
        return DashboardKpis(
            total_ofertas=total,
            nuevas_hoy=nuevas_hoy,
            tasa_filtrado=round(last_run.filtering_rate(), 3) if last_run else 0.0,
            latencia_media_horas=round(latencia, 2),
            score_promedio=round(float(score_avg or 0.0), 3),
            ultima_ejecucion=last_run.fecha_ejecucion if last_run else None,
            estado_pipeline=PipelineHealthPolicy.evaluate(last_run, now=now),
        )
