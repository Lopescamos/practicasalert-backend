from __future__ import annotations

from typing import Protocol

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.queries.list_pipeline_runs_query import ListPipelineRunsQuery


class PipelineRunQueryService(Protocol):
    async def list(self, query: ListPipelineRunsQuery) -> list[PipelineRun]: ...
