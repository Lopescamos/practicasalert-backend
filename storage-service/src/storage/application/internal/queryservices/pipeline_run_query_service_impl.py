from __future__ import annotations

from collections.abc import Callable
from typing import Any

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.queries.list_pipeline_runs_query import ListPipelineRunsQuery
from storage.domain.repositories.pipeline_run_repository import PipelineRunRepository


class PipelineRunQueryServiceImpl:
    def __init__(
        self,
        session_factory: Any,
        repository_builder: Callable[[Any], PipelineRunRepository],
    ) -> None:
        self._session_factory = session_factory
        self._repository_builder = repository_builder

    async def list(self, query: ListPipelineRunsQuery) -> list[PipelineRun]:
        async with self._session_factory() as session:
            repository = self._repository_builder(session)
            return await repository.list_recent(query.limit)
