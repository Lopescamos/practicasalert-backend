from __future__ import annotations

from typing import Protocol

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.queries.check_existing_ofertas_query import (
    CheckExistingOfertasQuery,
)
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.ofertas_check_result import OfertasCheckResult


class OfertaQueryService(Protocol):
    async def check_existing(self, query: CheckExistingOfertasQuery) -> OfertasCheckResult: ...

    async def list(self, query: ListOfertasQuery) -> list[Oferta]: ...
