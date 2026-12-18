from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.ext.asyncio import AsyncSession

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.queries.list_ofertas_query import ListOfertasQuery
from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.repositories.oferta_repository import OfertaRepository
from storage.infrastructure.persistence.assemblers.oferta_persistence_assembler import (
    OfertaPersistenceAssembler as Mapper,
)
from storage.infrastructure.persistence.entities.oferta_persistence_entity import (
    OfertaPersistenceEntity as Row,
)
from storage.kernel.domain.event_dispatcher import EventDispatcher


class OfertaRepositoryImpl(OfertaRepository):
    def __init__(self, session: AsyncSession, dispatcher: EventDispatcher) -> None:
        self._session = session
        self._dispatcher = dispatcher

    async def find_existing_ids(self, ids: Sequence[OfertaId]) -> set[str]:
        values = [i.value for i in ids]
        if not values:
            return set()
        stmt = select(Row.id).where(Row.id.in_(values))
        return set((await self._session.execute(stmt)).scalars().all())

    async def find_by_id(self, id: OfertaId) -> Oferta | None:
        entity = await self._session.get(Row, id.value)
        return Mapper.to_domain(entity) if entity else None

    async def add_all_new(self, ofertas: Sequence[Oferta]) -> list[Oferta]:
        if not ofertas:
            return []
        rows = [Mapper.to_row(o) for o in ofertas]
        # INSERT ... ON CONFLICT DO NOTHING: la idempotencia no depende solo del /check previo.
        insert = postgresql.insert if self._dialect() == "postgresql" else sqlite.insert
        await self._session.execute(insert(Row).values(rows).on_conflict_do_nothing())
        await self._session.flush()
        await self._dispatch(ofertas)
        return list(ofertas)

    async def save(self, oferta: Oferta) -> Oferta:
        await self._session.merge(Mapper.to_persistence(oferta))
        await self._session.flush()
        await self._dispatch([oferta])
        return oferta

    async def list_by(self, query: ListOfertasQuery) -> list[Oferta]:
        stmt = select(Row).order_by(Row.fecha_deteccion.desc())
        if query.fuente is not None:
            stmt = stmt.where(Row.fuente == query.fuente.value)
        if query.min_score is not None:
            stmt = stmt.where(Row.score >= query.min_score)
        if query.solo_notificadas is not None:
            stmt = stmt.where(Row.notificada.is_(query.solo_notificadas))
        if query.search:
            pattern = f"%{query.search.lower()}%"
            stmt = stmt.where(
                func.lower(Row.titulo).like(pattern) | func.lower(Row.empresa).like(pattern)
            )
        rows = (await self._session.execute(stmt.limit(query.limit))).scalars().all()
        return [Mapper.to_domain(r) for r in rows]

    async def count_all(self) -> int:
        return (await self._session.execute(select(func.count()).select_from(Row))).scalar_one()

    async def count_detected_since(self, since: datetime) -> int:
        stmt = select(func.count()).select_from(Row).where(Row.fecha_deteccion >= since)
        return (await self._session.execute(stmt)).scalar_one()

    async def average_score(self) -> float | None:
        return (await self._session.execute(select(func.avg(Row.score)))).scalar()

    async def find_most_recent(self, limit: int) -> list[Oferta]:
        stmt = select(Row).order_by(Row.fecha_deteccion.desc()).limit(limit)
        return [Mapper.to_domain(r) for r in (await self._session.execute(stmt)).scalars().all()]

    def _dialect(self) -> str:
        return self._session.get_bind().dialect.name

    async def _dispatch(self, ofertas: Sequence[Oferta]) -> None:
        for oferta in ofertas:
            for event in oferta.pull_events():
                await self._dispatcher.dispatch(event)
