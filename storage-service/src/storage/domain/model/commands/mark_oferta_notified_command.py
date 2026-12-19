from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class MarkOfertaNotifiedCommand:
    oferta_id: str
