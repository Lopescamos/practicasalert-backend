from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.oferta_id import OfertaId


class _FakeTransaction:
    is_active = True

    async def __aenter__(self) -> _FakeTransaction:
        return self

    async def __aexit__(self, *exc) -> None:
        return None

    async def rollback(self) -> None:
        self.is_active = False


class _FakeSession:
    async def __aenter__(self) -> _FakeSession:
        return self

    async def __aexit__(self, *exc) -> None:
        return None

    def begin(self) -> _FakeTransaction:
        return _FakeTransaction()


def fake_session_factory() -> _FakeSession:
    return _FakeSession()


class FakeOfertaRepository:
    def __init__(self) -> None:
        self.items: dict[str, Oferta] = {}

    async def find_existing_ids(self, ids: Sequence[OfertaId]) -> set[str]:
        return {i.value for i in ids if i.value in self.items}

    async def find_by_id(self, id: OfertaId) -> Oferta | None:
        return self.items.get(id.value)

    async def add_all_new(self, ofertas: Sequence[Oferta]) -> list[Oferta]:
        for o in ofertas:
            self.items.setdefault(o.id.value, o)
        return list(ofertas)

    async def save(self, oferta: Oferta) -> Oferta:
        self.items[oferta.id.value] = oferta
        return oferta

    async def list_by(self, query: ListOfertasQuery) -> list[Oferta]:
        return list(self.items.values())[: query.limit]

    async def count_all(self) -> int:
        return len(self.items)

    async def count_detected_since(self, since: datetime) -> int:
        return sum(1 for o in self.items.values() if o.fecha_deteccion >= since)

    async def average_score(self) -> float | None:
        scores = [o.score.value for o in self.items.values() if o.score]
        return sum(scores) / len(scores) if scores else None

    async def find_most_recent(self, limit: int) -> list[Oferta]:
        return sorted(self.items.values(), key=lambda o: o.fecha_deteccion, reverse=True)[:limit]


class FakePipelineRunRepository:
    def __init__(self) -> None:
        self.items: dict[str, PipelineRun] = {}

    async def save(self, run: PipelineRun) -> PipelineRun:
        self.items[run.id] = run
        return run

    async def list_recent(self, limit: int) -> list[PipelineRun]:
        return sorted(self.items.values(), key=lambda r: r.fecha_ejecucion, reverse=True)[:limit]

    async def find_last(self) -> PipelineRun | None:
        runs = await self.list_recent(1)
        return runs[0] if runs else None
