from __future__ import annotations

from typing import Protocol

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.kernel.application.result import ApplicationError, Result


class PipelineRunCommandService(Protocol):
    async def register(
        self, command: RegisterPipelineRunCommand
    ) -> Result[PipelineRun, ApplicationError]: ...
