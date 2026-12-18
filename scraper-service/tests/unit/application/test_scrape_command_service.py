from __future__ import annotations

from scraper.application.internal.commandservices.scrape_command_service_impl import (
    ScrapeCommandServiceImpl,
)
from scraper.application.internal.outboundservices.sources.raw_listing import RawListing
from scraper.domain.model.commands.run_scrape_command import RunScrapeCommand
from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.kernel.application.result import Failure, Success
from scraper.kernel.domain.event_dispatcher import EventDispatcher
from tests.conftest import FakeSource, listing


async def test_one_source_down_does_not_break_the_cycle(clock) -> None:
    service = ScrapeCommandServiceImpl(
        [
            FakeSource(Fuente.PRACTICAS_PE, [listing(1), listing(2), listing(1)]),
            FakeSource(Fuente.BUMERAN, error=TimeoutError("timeout")),
        ],
        EventDispatcher(),
        clock,
    )
    result = await service.run(RunScrapeCommand())

    assert isinstance(result, Success)
    assert len(result.value.ofertas) == 2
    assert Fuente.BUMERAN in result.value.fuentes_fallidas


async def test_invalid_listings_are_discarded(clock) -> None:
    bad = RawListing(titulo="", empresa="Acme", url="https://x.pe/9")
    service = ScrapeCommandServiceImpl(
        [FakeSource(Fuente.BUMERAN, [bad, listing(1)])], EventDispatcher(), clock
    )
    result = await service.run(RunScrapeCommand())
    assert isinstance(result, Success) and len(result.value.ofertas) == 1


async def test_filter_by_fuente(clock) -> None:
    service = ScrapeCommandServiceImpl(
        [
            FakeSource(Fuente.PRACTICAS_PE, [listing(1)]),
            FakeSource(Fuente.BUMERAN, [listing(2, "b.pe")]),
        ],
        EventDispatcher(),
        clock,
    )
    result = await service.run(RunScrapeCommand(fuentes=(Fuente.BUMERAN,)))
    assert isinstance(result, Success)
    assert [o.fuente for o in result.value.ofertas] == [Fuente.BUMERAN]


async def test_no_matching_source_is_a_validation_error(clock) -> None:
    service = ScrapeCommandServiceImpl([FakeSource(Fuente.PRACTICAS_PE)], EventDispatcher(), clock)
    result = await service.run(RunScrapeCommand(fuentes=(Fuente.BUMERAN,)))
    assert isinstance(result, Failure) and result.error.code == "validation_error"
