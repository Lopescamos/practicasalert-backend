from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime
from typing import Any

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.commands.mark_oferta_notified_command import (
    MarkOfertaNotifiedCommand,
)
from storage.domain.model.commands.register_ofertas_command import RegisterOfertasCommand
from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.repositories.oferta_repository import OfertaRepository
from storage.kernel.application.result import ApplicationError, Failure, Result, Success
from storage.kernel.application.transactional import transactional
from storage.kernel.time import utc_now

logger = logging.getLogger(__name__)


class OfertaCommandServiceImpl:
    def __init__(
        self,
        session_factory: Any,
        repository_builder: Callable[[Any], OfertaRepository],
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._session_factory = session_factory
        self._repository_builder = repository_builder
        self._clock = clock
        self._session: Any = None

    @transactional
    async def register_new(
        self, command: RegisterOfertasCommand
    ) -> Result[list[Oferta], ApplicationError]:
        if not command.ofertas:
            return Success([])

        detected_at = self._clock()
        try:
            candidatas = [
                Oferta.register(data, detected_at=detected_at) for data in command.ofertas
            ]
        except ValueError as exc:
            return Failure(ApplicationError.validation_error("oferta", str(exc)))

        # Deduplicación dentro del propio lote (mismo id repetido en la request).
        unicas: dict[str, Oferta] = {}
        for oferta in candidatas:
            unicas.setdefault(oferta.id.value, oferta)

        repository = self._repository_builder(self._session)
        existentes = await repository.find_existing_ids([OfertaId(i) for i in unicas])
        nuevas = [o for key, o in unicas.items() if key not in existentes]
        if not nuevas:
            return Success([])

        try:
            guardadas = await repository.add_all_new(nuevas)
        except Exception as exc:  # noqa: BLE001 — se traduce a Result, nunca se propaga
            return Failure(ApplicationError.unexpected("register-ofertas", str(exc)))

        logger.info(
            "ofertas-registradas",
            extra={"guardadas": len(guardadas), "recibidas": len(command.ofertas)},
        )
        return Success(guardadas)

    @transactional
    async def mark_notified(
        self, command: MarkOfertaNotifiedCommand
    ) -> Result[str, ApplicationError]:
        try:
            oferta_id = OfertaId(command.oferta_id)
        except ValueError as exc:
            return Failure(ApplicationError.validation_error("oferta_id", str(exc)))

        repository = self._repository_builder(self._session)
        oferta = await repository.find_by_id(oferta_id)
        if oferta is None:
            return Failure(ApplicationError.not_found("Oferta", oferta_id.value))

        oferta.mark_as_notified(at=self._clock())
        try:
            await repository.save(oferta)
        except Exception as exc:  # noqa: BLE001
            return Failure(ApplicationError.unexpected("mark-oferta-notified", str(exc)))
        return Success(oferta_id.value)
