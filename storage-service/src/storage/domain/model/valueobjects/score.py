from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Score:
    """Relevancia normalizada de una oferta frente al perfil (0..1). La calcula filter-service."""

    value: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.value <= 1.0:
            raise ValueError("[Score] value must be within 0..1")
