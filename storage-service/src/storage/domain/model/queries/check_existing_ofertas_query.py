from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CheckExistingOfertasQuery:
    ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if any(not i or not i.strip() for i in self.ids):
            raise ValueError("[CheckExistingOfertasQuery] ids cannot contain empty values")
