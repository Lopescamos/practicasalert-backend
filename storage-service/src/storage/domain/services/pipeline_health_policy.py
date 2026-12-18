from __future__ import annotations

from datetime import datetime, timedelta

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.valueobjects.estado_pipeline import EstadoPipeline


class PipelineHealthPolicy:
    """
    Regla de negocio del semáforo:
    - sin ejecuciones registradas → WARNING
    - última ejecución con error  → ERROR
    - última ejecución hace más de ``MAX_AGE`` → WARNING (se incumple el SLA de detección diaria)
    - en otro caso → OK
    """

    MAX_AGE = timedelta(days=2)

    @classmethod
    def evaluate(cls, last_run: PipelineRun | None, *, now: datetime) -> EstadoPipeline:
        if last_run is None:
            return EstadoPipeline.WARNING
        if last_run.failed():
            return EstadoPipeline.ERROR
        if last_run.is_older_than(cls.MAX_AGE, now=now):
            return EstadoPipeline.WARNING
        return EstadoPipeline.OK
