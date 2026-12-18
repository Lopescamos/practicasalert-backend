from __future__ import annotations

from dataclasses import dataclass

from storage.domain.model.valueobjects.fuente import Fuente


@dataclass(frozen=True, slots=True)
class ListOfertasQuery:
    fuente: Fuente | None = None
    min_score: float | None = None
    solo_notificadas: bool | None = None
    search: str | None = None
    limit: int = 200

    def __post_init__(self) -> None:
        if self.limit <= 0 or self.limit > 1000:
            raise ValueError("[ListOfertasQuery] limit must be within 1..1000")
        if self.min_score is not None and not 0.0 <= self.min_score <= 1.0:
            raise ValueError("[ListOfertasQuery] min_score must be within 0..1")
        if self.search is not None and len(self.search) > 200:
            raise ValueError("[ListOfertasQuery] search must have at most 200 characters")
