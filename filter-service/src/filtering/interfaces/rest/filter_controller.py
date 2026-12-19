from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from filtering.application.commandservices.filter_command_service import FilterCommandService
from filtering.application.queryservices.filter_criteria_query_service import (
    FilterCriteriaQueryService,
)
from filtering.domain.model.queries.get_filter_criteria_query import GetFilterCriteriaQuery
from filtering.interfaces.rest.exception_handlers import raise_from_error
from filtering.interfaces.rest.resources.filter_resources import (
    FilterConfigResource,
    FilterRequestResource,
)
from filtering.interfaces.rest.resources.oferta_resources import OfertaInResource
from filtering.interfaces.rest.transform.filter_assemblers import (
    FilterConfigResourceAssembler,
    FilterOfertasCommandFromResourceAssembler,
    OfertaResourceFromEntityAssembler,
)
from filtering.kernel.application.result import Failure

router = APIRouter(tags=["filter"])


def _command_service(request: Request) -> FilterCommandService:
    return request.app.state.filter_command_service


def _query_service(request: Request) -> FilterCriteriaQueryService:
    return request.app.state.filter_criteria_query_service


@router.post("/filter", response_model=list[OfertaInResource], summary="Puntúa y filtra ofertas")
async def filter_ofertas(
    body: FilterRequestResource, service: FilterCommandService = Depends(_command_service)
) -> list[OfertaInResource]:
    result = await service.filter(FilterOfertasCommandFromResourceAssembler.to_command(body))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    return [OfertaResourceFromEntityAssembler.to_resource(o) for o in result.value]


@router.get("/config", response_model=FilterConfigResource, summary="Criterio vigente")
async def get_config(
    service: FilterCriteriaQueryService = Depends(_query_service),
) -> FilterConfigResource:
    return FilterConfigResourceAssembler.to_resource(await service.get(GetFilterCriteriaQuery()))
