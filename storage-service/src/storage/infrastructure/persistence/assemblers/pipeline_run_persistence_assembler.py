from __future__ import annotations

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.valueobjects.estado_run import EstadoRun
from storage.infrastructure.persistence.assemblers.datetime_utils import aware
from storage.infrastructure.persistence.entities.pipeline_run_persistence_entity import (
    PipelineRunPersistenceEntity,
)


class PipelineRunPersistenceAssembler:
    @staticmethod
    def to_domain(entity: PipelineRunPersistenceEntity) -> PipelineRun:
        return PipelineRun.restore(
            id=entity.id,
            fecha_ejecucion=aware(entity.fecha_ejecucion),
            ofertas_scrapeadas=entity.ofertas_scrapeadas,
            ofertas_filtradas=entity.ofertas_filtradas,
            ofertas_nuevas=entity.ofertas_nuevas,
            duracion_segundos=entity.duracion_segundos,
            estado=EstadoRun(entity.estado),
        )

    @staticmethod
    def to_persistence(run: PipelineRun) -> PipelineRunPersistenceEntity:
        return PipelineRunPersistenceEntity(
            id=run.id,
            fecha_ejecucion=run.fecha_ejecucion,
            ofertas_scrapeadas=run.ofertas_scrapeadas,
            ofertas_filtradas=run.ofertas_filtradas,
            ofertas_nuevas=run.ofertas_nuevas,
            duracion_segundos=run.duracion_segundos,
            estado=run.estado.value,
        )
