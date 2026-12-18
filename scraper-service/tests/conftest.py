from __future__ import annotations

from datetime import UTC, datetime

import pytest

from scraper.application.internal.outboundservices.sources.raw_listing import RawListing
from scraper.domain.model.valueobjects.fuente import Fuente

NOW = datetime(2026, 12, 18, 15, 0, tzinfo=UTC)


class FakeSource:
    def __init__(
        self,
        fuente: Fuente,
        listings: list[RawListing] | None = None,
        error: Exception | None = None,
    ) -> None:
        self._fuente = fuente
        self._listings = listings or []
        self._error = error

    @property
    def fuente(self) -> Fuente:
        return self._fuente

    async def fetch(self) -> list[RawListing]:
        if self._error:
            raise self._error
        return self._listings


def listing(n: int, host: str = "www.practicas.pe") -> RawListing:
    return RawListing(titulo=f"Practicante {n}", empresa="Acme", url=f"https://{host}/o/{n}")


@pytest.fixture
def clock():
    return lambda: NOW
