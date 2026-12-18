from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.domain.model.events.pipeline_run_registered_event import (
    PipelineRunRegisteredEvent,
)
from storage.domain.model.valueobjects.estado_run import EstadoRun
from storage.kernel.domain import AbstractDomainAggregateRoot


@dataclass
class PipelineRun(AbstractDomainAggregateRoot):
    """Una ejecución completa del pipeline (scrape → filter → save → notify)."""

    id: str
    fecha_ejecucion: datetime
    ofertas_scrapeadas: int
    ofertas_filtradas: int
    ofertas_nuevas: int
    duracion_segundos: float
    estado: EstadoRun

    def __post_init__(self) -> None:
        if not self.id or not self.id.strip() or len(self.id) > 64:
            raise ValueError("[PipelineRun] id must have 1..64 characters")
        for name in ("ofertas_scrapeadas", "ofertas_filtradas", "ofertas_nuevas"):
            if getattr(self, name) < 0:
                raise ValueError(f"[PipelineRun] {name} cannot be negative")
        if self.duracion_segundos < 0:
            raise ValueError("[PipelineRun] duracion_segundos cannot be negative")
        if self.ofertas_filtradas > self.ofertas_scrapeadas:
            raise ValueError("[PipelineRun] ofertas_filtradas cannot exceed ofertas_scrapeadas")
        if self.ofertas_nuevas > self.ofertas_filtradas:
            raise ValueError("[PipelineRun] ofertas_nuevas cannot exceed ofertas_filtradas")

    @classmethod
    def restore(
        cls,
        *,
        id: str,
        fecha_ejecucion: datetime,
        ofertas_scrapeadas: int,
        ofertas_filtradas: int,
        ofertas_nuevas: int,
        duracion_segundos: float,
        estado: EstadoRun,
    ) -> PipelineRun:
        return cls(
            id=id,
            fecha_ejecucion=fecha_ejecucion,
            ofertas_scrapeadas=ofertas_scrapeadas,
            ofertas_filtradas=ofertas_filtradas,
            ofertas_nuevas=ofertas_nuevas,
            duracion_segundos=duracion_segundos,
            estado=estado,
        )

    @classmethod
    def register(cls, command: RegisterPipelineRunCommand) -> PipelineRun:
        run = cls(
            id=command.id,
            fecha_ejecucion=command.fecha_ejecucion,
            ofertas_scrapeadas=command.ofertas_scrapeadas,
            ofertas_filtradas=command.ofertas_filtradas,
            ofertas_nuevas=command.ofertas_nuevas,
            duracion_segundos=command.duracion_segundos,
            estado=EstadoRun(command.estado),
        )
        run._register_event(
            PipelineRunRegisteredEvent(
                run_id=run.id,
                estado=run.estado.value,
                ofertas_nuevas=run.ofertas_nuevas,
                fecha_ejecucion=run.fecha_ejecucion,
            )
        )
        return run

    def filtering_rate(self) -> float:
        """Proporción de ofertas scrapeadas que pasaron el filtro."""
        if self.ofertas_scrapeadas == 0:
            return 0.0
        return self.ofertas_filtradas / self.ofertas_scrapeadas

    def failed(self) -> bool:
        return self.estado is EstadoRun.ERROR

    def is_older_than(self, max_age: timedelta, *, now: datetime) -> bool:
        return self.fecha_ejecucion < now - max_age
