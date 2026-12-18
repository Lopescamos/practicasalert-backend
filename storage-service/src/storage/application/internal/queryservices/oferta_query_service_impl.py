from __future__ import annotations

from collections.abc import Callable
from typing import Any

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.queries.check_existing_ofertas_query import (
    CheckExistingOfertasQuery,
)
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.model.valueobjects.ofertas_check_result import OfertasCheckResult
from storage.domain.repositories.oferta_repository import OfertaRepository


class OfertaQueryServiceImpl:
    def __init__(
        self,
        session_factory: Any,
        repository_builder: Callable[[Any], OfertaRepository],
    ) -> None:
        self._session_factory = session_factory
        self._repository_builder = repository_builder

    async def check_existing(self, query: CheckExistingOfertasQuery) -> OfertasCheckResult:
        async with self._session_factory() as session:
            repository = self._repository_builder(session)
            existentes = await repository.find_existing_ids([OfertaId(i) for i in query.ids])
        nuevos = [i for i in query.ids if i not in existentes]
        return OfertasCheckResult(nuevos=nuevos, existentes=sorted(existentes))

    async def list(self, query: ListOfertasQuery) -> list[Oferta]:
        async with self._session_factory() as session:
            repository = self._repository_builder(session)
            return await repository.list_by(query)
