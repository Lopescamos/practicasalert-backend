from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.repositories.pipeline_run_repository import PipelineRunRepository
from storage.infrastructure.persistence.assemblers.pipeline_run_persistence_assembler import (
    PipelineRunPersistenceAssembler as Mapper,
)
from storage.infrastructure.persistence.entities.pipeline_run_persistence_entity import (
    PipelineRunPersistenceEntity as Row,
)
from storage.kernel.domain.event_dispatcher import EventDispatcher


class PipelineRunRepositoryImpl(PipelineRunRepository):
    def __init__(self, session: AsyncSession, dispatcher: EventDispatcher) -> None:
        self._session = session
        self._dispatcher = dispatcher

    async def save(self, run: PipelineRun) -> PipelineRun:
        events = run.pull_events()
        await self._session.merge(Mapper.to_persistence(run))  # upsert por PK
        await self._session.flush()
        for event in events:
            await self._dispatcher.dispatch(event)
        return run

    async def list_recent(self, limit: int) -> list[PipelineRun]:
        stmt = select(Row).order_by(Row.fecha_ejecucion.desc()).limit(limit)
        return [Mapper.to_domain(r) for r in (await self._session.execute(stmt)).scalars().all()]

    async def find_last(self) -> PipelineRun | None:
        stmt = select(Row).order_by(Row.fecha_ejecucion.desc()).limit(1)
        entity = (await self._session.execute(stmt)).scalars().first()
        return Mapper.to_domain(entity) if entity else None
