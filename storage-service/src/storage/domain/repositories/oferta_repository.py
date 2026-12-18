from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.oferta_id import OfertaId


class OfertaRepository(Protocol):
    async def find_existing_ids(self, ids: Sequence[OfertaId]) -> set[str]: ...

    async def find_by_id(self, id: OfertaId) -> Oferta | None: ...

    async def add_all_new(self, ofertas: Sequence[Oferta]) -> list[Oferta]:
        """Inserta ignorando conflictos de clave (red de seguridad de la idempotencia)."""
        ...

    async def save(self, oferta: Oferta) -> Oferta: ...

    async def list_by(self, query: ListOfertasQuery) -> list[Oferta]: ...

    async def count_all(self) -> int: ...

    async def count_detected_since(self, since: datetime) -> int: ...

    async def average_score(self) -> float | None: ...

    async def find_most_recent(self, limit: int) -> list[Oferta]: ...
