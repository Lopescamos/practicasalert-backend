from __future__ import annotations

import pytest

from scraper.domain.model.aggregates.scrape_result import ScrapeResult
from scraper.domain.model.entities.oferta_scrapeada import OfertaScrapeada
from scraper.domain.model.events.scrape_completed_event import ScrapeCompletedEvent
from scraper.domain.model.valueobjects.fuente import Fuente
from tests.conftest import NOW


def _oferta(url: str) -> OfertaScrapeada:
    return OfertaScrapeada.from_listing(
        titulo=" Practicante ",
        empresa="Acme",
        url=url,
        fuente=Fuente.PRACTICAS_PE,
        fecha_publicacion=NOW,
    )


def test_id_is_sha1_prefix_of_url() -> None:
    a, b = _oferta("https://x.pe/1"), _oferta("https://x.pe/1")
    assert a.id == b.id and len(a.id.value) == 24
    assert a.titulo == "Practicante"


def test_from_listing_rejects_relative_url_and_empty_fields() -> None:
    with pytest.raises(ValueError):
        _oferta("/relativa")
    with pytest.raises(ValueError):
        OfertaScrapeada.from_listing(
            titulo="",
            empresa="A",
            url="https://x.pe/1",
            fuente=Fuente.BUMERAN,
            fecha_publicacion=NOW,
        )


def test_result_deduplicates_and_records_failures() -> None:
    result = ScrapeResult.start(NOW)
    result.add_ofertas(Fuente.PRACTICAS_PE, [_oferta("https://x.pe/1"), _oferta("https://x.pe/1")])
    result.record_failure(Fuente.BUMERAN, "timeout")
    result.complete(NOW)

    assert len(result.ofertas) == 1
    (event,) = result.pull_events()
    assert isinstance(event, ScrapeCompletedEvent)
    assert event.fuentes_fallidas == {"bumeran": "timeout"}


def test_completed_result_is_closed() -> None:
    result = ScrapeResult.start(NOW)
    result.complete(NOW)
    with pytest.raises(ValueError):
        result.add_ofertas(Fuente.BUMERAN, [])
