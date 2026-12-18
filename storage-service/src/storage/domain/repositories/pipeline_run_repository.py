from __future__ import annotations

from typing import Protocol

from storage.domain.model.aggregates.pipeline_run import PipelineRun


class PipelineRunRepository(Protocol):
    async def save(self, run: PipelineRun) -> PipelineRun:
        """Upsert por id: n8n puede reintentar el registro del mismo run."""
        ...

    async def list_recent(self, limit: int) -> list[PipelineRun]: ...

    async def find_last(self) -> PipelineRun | None: ...
