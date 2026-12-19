from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ListPipelineRunsQuery:
    limit: int = 30

    def __post_init__(self) -> None:
        if self.limit <= 0 or self.limit > 200:
            raise ValueError("[ListPipelineRunsQuery] limit must be within 1..200")
