from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfertaNotificableData:
    id: str
    titulo: str
    empresa: str
    url: str
    score: float | None


@dataclass(frozen=True, slots=True)
class NotifyOfertasCommand:
    ofertas: tuple[OfertaNotificableData, ...]
