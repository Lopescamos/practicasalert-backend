from __future__ import annotations

from dataclasses import dataclass

from scraper.domain.model.valueobjects.fuente import Fuente


@dataclass(frozen=True, slots=True)
class RunScrapeCommand:
    """``fuentes`` vacío = todas las fuentes configuradas."""

    fuentes: tuple[Fuente, ...] = ()
