from __future__ import annotations

from collections.abc import Callable
from typing import Any

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.domain.repositories.pipeline_run_repository import PipelineRunRepository
from storage.kernel.application.result import ApplicationError, Failure, Result, Success
from storage.kernel.application.transactional import transactional


class PipelineRunCommandServiceImpl:
    def __init__(
        self,
        session_factory: Any,
        repository_builder: Callable[[Any], PipelineRunRepository],
    ) -> None:
        self._session_factory = session_factory
        self._repository_builder = repository_builder
        self._session: Any = None

    @transactional
    async def register(
        self, command: RegisterPipelineRunCommand
    ) -> Result[PipelineRun, ApplicationError]:
        try:
            run = PipelineRun.register(command)
        except ValueError as exc:
            return Failure(ApplicationError.validation_error("pipeline_run", str(exc)))

        repository = self._repository_builder(self._session)
        try:
            saved = await repository.save(run)
        except Exception as exc:  # noqa: BLE001
            return Failure(ApplicationError.unexpected("register-pipeline-run", str(exc)))
        return Success(saved)
