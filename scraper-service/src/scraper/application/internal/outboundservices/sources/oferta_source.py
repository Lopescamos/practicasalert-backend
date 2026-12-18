from __future__ import annotations

from typing import Protocol

from scraper.application.internal.outboundservices.sources.raw_listing import RawListing
from scraper.domain.model.valueobjects.fuente import Fuente


class OfertaSource(Protocol):
    """Puerto hacia un portal de empleo. Cómo se obtiene el HTML es asunto de infrastructure."""

    @property
    def fuente(self) -> Fuente: ...

    async def fetch(self) -> list[RawListing]: ...
