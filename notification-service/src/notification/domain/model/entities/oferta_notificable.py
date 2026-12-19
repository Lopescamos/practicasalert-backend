from __future__ import annotations

from dataclasses import dataclass

from notification.domain.model.valueobjects.score import Score


@dataclass(frozen=True, slots=True)
class OfertaNotificable:
    id: str
    titulo: str
    empresa: str
    url: str
    score: Score | None

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("[OfertaNotificable] id cannot be empty")
