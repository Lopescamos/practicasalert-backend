from __future__ import annotations

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.interfaces.rest.resources.pipeline_run_resources import (
    PipelineRunInResource,
    PipelineRunResource,
)


class RegisterPipelineRunCommandFromResourceAssembler:
    @staticmethod
    def to_command(resource: PipelineRunInResource) -> RegisterPipelineRunCommand:
        return RegisterPipelineRunCommand(**resource.model_dump())


class PipelineRunResourceFromEntityAssembler:
    @staticmethod
    def to_resource(run: PipelineRun) -> PipelineRunResource:
        return PipelineRunResource(
            id=run.id,
            fecha_ejecucion=run.fecha_ejecucion,
            ofertas_scrapeadas=run.ofertas_scrapeadas,
            ofertas_filtradas=run.ofertas_filtradas,
            ofertas_nuevas=run.ofertas_nuevas,
            duracion_segundos=run.duracion_segundos,
            estado=run.estado.value,
        )
