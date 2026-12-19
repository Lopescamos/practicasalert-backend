from __future__ import annotations

import logging

from filtering.domain.model.commands.filter_ofertas_command import FilterOfertasCommand
from filtering.domain.model.entities.oferta_candidata import OfertaCandidata
from filtering.domain.model.valueobjects.fuente import Fuente
from filtering.domain.repositories.filter_criteria_repository import FilterCriteriaRepository
from filtering.kernel.application.result import ApplicationError, Failure, Result, Success

logger = logging.getLogger(__name__)


class FilterCommandServiceImpl:
    def __init__(self, criteria_repository: FilterCriteriaRepository) -> None:
        self._criteria_repository = criteria_repository

    async def filter(
        self, command: FilterOfertasCommand
    ) -> Result[list[OfertaCandidata], ApplicationError]:
        current = await self._criteria_repository.get_current()
        try:
            criteria = current.override(keywords=command.keywords, min_score=command.min_score)
            candidatas = [
                OfertaCandidata(
                    id=d.id,
                    titulo=d.titulo,
                    empresa=d.empresa,
                    fecha_publicacion=d.fecha_publicacion,
                    url=d.url,
                    descripcion=d.descripcion,
                    fuente=Fuente(d.fuente),
                )
                for d in command.ofertas
            ]
        except ValueError as exc:
            return Failure(ApplicationError.validation_error("filtro", str(exc)))

        relevantes = criteria.apply(candidatas)
        logger.info(
            "ofertas-filtradas", extra={"recibidas": len(candidatas), "relevantes": len(relevantes)}
        )
        return Success(relevantes)
