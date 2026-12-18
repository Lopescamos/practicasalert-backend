from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request

from storage.application.commandservices.pipeline_run_command_service import (
    PipelineRunCommandService,
)
from storage.application.queryservices.pipeline_run_query_service import (
    PipelineRunQueryService,
)
from storage.domain.model.queries.list_pipeline_runs_query import ListPipelineRunsQuery
from storage.interfaces.rest.exception_handlers import raise_from_error
from storage.interfaces.rest.resources.pipeline_run_resources import (
    PipelineRunInResource,
    PipelineRunResource,
)
from storage.interfaces.rest.transform.pipeline_run_assemblers import (
    PipelineRunResourceFromEntityAssembler as ResponseMapper,
)
from storage.interfaces.rest.transform.pipeline_run_assemblers import (
    RegisterPipelineRunCommandFromResourceAssembler as CommandMapper,
)
from storage.kernel.application.result import Failure

router = APIRouter(tags=["runs"])


def _command_service(request: Request) -> PipelineRunCommandService:
    return request.app.state.pipeline_run_command_service


def _query_service(request: Request) -> PipelineRunQueryService:
    return request.app.state.pipeline_run_query_service


@router.post(
    "/runs", response_model=PipelineRunResource, summary="Registra una ejecución del pipeline"
)
async def save_run(
    body: PipelineRunInResource,
    service: PipelineRunCommandService = Depends(_command_service),
) -> PipelineRunResource:
    result = await service.register(CommandMapper.to_command(body))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    return ResponseMapper.to_resource(result.value)


@router.get("/runs", response_model=list[PipelineRunResource], summary="Últimas ejecuciones")
async def list_runs(
    limit: int = Query(default=30, ge=1, le=200),
    service: PipelineRunQueryService = Depends(_query_service),
) -> list[PipelineRunResource]:
    runs = await service.list(ListPipelineRunsQuery(limit=limit))
    return [ResponseMapper.to_resource(r) for r in runs]
