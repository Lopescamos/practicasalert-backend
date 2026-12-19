from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from storage.application.commandservices.oferta_command_service import OfertaCommandService
from storage.application.queryservices.oferta_query_service import OfertaQueryService
from storage.domain.model.commands.mark_oferta_notified_command import (
    MarkOfertaNotifiedCommand,
)
from storage.domain.model.queries.check_existing_ofertas_query import (
    CheckExistingOfertasQuery,
)
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.fuente import Fuente
from storage.interfaces.rest.exception_handlers import raise_from_error
from storage.interfaces.rest.resources.oferta_resources import (
    CheckRequestResource,
    CheckResponseResource,
    OfertaNotificadaResource,
    OfertaResource,
    SaveRequestResource,
    SaveResponseResource,
)
from storage.interfaces.rest.transform.oferta_resource_from_entity_assembler import (
    OfertaResourceFromEntityAssembler as ResponseMapper,
)
from storage.interfaces.rest.transform.register_ofertas_command_from_resource_assembler import (
    RegisterOfertasCommandFromResourceAssembler as CommandMapper,
)
from storage.kernel.application.result import Failure

router = APIRouter(tags=["ofertas"])


def _command_service(request: Request) -> OfertaCommandService:
    return request.app.state.oferta_command_service


def _query_service(request: Request) -> OfertaQueryService:
    return request.app.state.oferta_query_service


@router.post(
    "/check", response_model=CheckResponseResource, summary="Separa ids nuevos de existentes"
)
async def check(
    body: CheckRequestResource, service: OfertaQueryService = Depends(_query_service)
) -> CheckResponseResource:
    try:
        query = CheckExistingOfertasQuery(ids=tuple(body.ids))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    result = await service.check_existing(query)
    return CheckResponseResource(nuevos=result.nuevos, existentes=result.existentes)


@router.post(
    "/save", response_model=SaveResponseResource, summary="Persiste solo las ofertas nuevas"
)
async def save(
    body: SaveRequestResource, service: OfertaCommandService = Depends(_command_service)
) -> SaveResponseResource:
    result = await service.register_new(CommandMapper.to_command(body))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    ofertas = [ResponseMapper.to_resource(o) for o in result.value]
    return SaveResponseResource(guardadas=len(ofertas), ofertas=ofertas)


@router.get("/ofertas", response_model=list[OfertaResource], summary="Lista ofertas con filtros")
async def list_ofertas(
    fuente: Fuente | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0.0, le=1.0),
    solo_notificadas: bool | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=200, ge=1, le=1000),
    service: OfertaQueryService = Depends(_query_service),
) -> list[OfertaResource]:
    query = ListOfertasQuery(
        fuente=fuente,
        min_score=min_score,
        solo_notificadas=solo_notificadas,
        search=search,
        limit=limit,
    )
    return [ResponseMapper.to_resource(o) for o in await service.list(query)]


@router.post(
    "/ofertas/{oferta_id}/notificada",
    response_model=OfertaNotificadaResource,
    summary="Marca una oferta como notificada (la invoca notification-service)",
)
async def marcar_notificada(
    oferta_id: str, service: OfertaCommandService = Depends(_command_service)
) -> OfertaNotificadaResource:
    result = await service.mark_notified(MarkOfertaNotifiedCommand(oferta_id=oferta_id))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    return OfertaNotificadaResource(oferta_id=result.value)
