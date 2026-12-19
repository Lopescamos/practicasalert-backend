from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Keyword:
    """Habilidad del perfil. Se normaliza en minúsculas y sin espacios sobrantes."""

    value: str

    def __post_init__(self) -> None:
        normalized = " ".join(self.value.split()).lower()
        if not normalized:
            raise ValueError("[Keyword] value cannot be empty")
        if len(normalized) > 50:
            raise ValueError("[Keyword] value must have at most 50 characters")
        object.__setattr__(self, "value", normalized)

    def appears_in(self, text: str) -> bool:
        return self.value in text
