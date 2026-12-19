from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse

from scraper.application.commandservices.scrape_command_service import ScrapeCommandService
from scraper.domain.model.commands.run_scrape_command import RunScrapeCommand
from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.interfaces.rest.exception_handlers import raise_from_error
from scraper.interfaces.rest.resources.oferta_resources import OfertaInResource
from scraper.interfaces.rest.transform.oferta_resource_from_entity_assembler import (
    OfertaResourceFromEntityAssembler as ResponseMapper,
)
from scraper.kernel.application.result import Failure

router = APIRouter(tags=["scrape"])


def _service(request: Request) -> ScrapeCommandService:
    return request.app.state.scrape_command_service


@router.get(
    "/scrape",
    response_model=list[OfertaInResource],
    summary="Extrae ofertas de practicas.pe y Bumeran (n8n lo invoca en cada ciclo)",
)
async def scrape(
    fuente: list[Fuente] = Query(default_factory=list),
    service: ScrapeCommandService = Depends(_service),
) -> JSONResponse:
    result = await service.run(RunScrapeCommand(fuentes=tuple(fuente)))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    scrape_result = result.value
    body = [ResponseMapper.to_resource(o).model_dump(mode="json") for o in scrape_result.ofertas]
    fallidas = ",".join(f.value for f in scrape_result.fuentes_fallidas)
    # El body mantiene el contrato (lista de OfertaIn); las fuentes caídas viajan en un header.
    headers = {"X-Fuentes-Fallidas": fallidas} if fallidas else {}
    return JSONResponse(content=body, headers=headers)
