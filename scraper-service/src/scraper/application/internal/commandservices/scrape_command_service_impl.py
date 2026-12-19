from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable, Sequence
from datetime import datetime

from scraper.application.internal.outboundservices.sources.oferta_source import OfertaSource
from scraper.application.internal.outboundservices.sources.raw_listing import RawListing
from scraper.domain.model.aggregates.scrape_result import ScrapeResult
from scraper.domain.model.commands.run_scrape_command import RunScrapeCommand
from scraper.domain.model.entities.oferta_scrapeada import OfertaScrapeada
from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.kernel.application.result import ApplicationError, Failure, Result, Success
from scraper.kernel.domain.event_dispatcher import EventDispatcher
from scraper.kernel.time import utc_now

logger = logging.getLogger(__name__)


class ScrapeCommandServiceImpl:
    def __init__(
        self,
        sources: Sequence[OfertaSource],
        dispatcher: EventDispatcher,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._sources = list(sources)
        self._dispatcher = dispatcher
        self._clock = clock

    async def run(self, command: RunScrapeCommand) -> Result[ScrapeResult, ApplicationError]:
        sources = [s for s in self._sources if not command.fuentes or s.fuente in command.fuentes]
        if not sources:
            return Failure(
                ApplicationError.validation_error("fuente", "ninguna fuente configurada coincide")
            )

        now = self._clock()
        result = ScrapeResult.start(now)
        outcomes = await asyncio.gather(*(s.fetch() for s in sources), return_exceptions=True)

        for source, outcome in zip(sources, outcomes, strict=True):
            if isinstance(outcome, BaseException):
                logger.warning(
                    "fuente-caida", extra={"fuente": source.fuente.value, "error": str(outcome)}
                )
                result.record_failure(source.fuente, str(outcome) or type(outcome).__name__)
                continue
            result.add_ofertas(source.fuente, self._to_entities(source.fuente, outcome, now))

        result.complete(self._clock())
        for event in result.pull_events():
            await self._dispatcher.dispatch(event)
        return Success(result)

    @staticmethod
    def _to_entities(
        fuente: Fuente, listings: list[RawListing], now: datetime
    ) -> list[OfertaScrapeada]:
        entities: list[OfertaScrapeada] = []
        descartadas = 0
        for raw in listings:
            try:
                entities.append(
                    OfertaScrapeada.from_listing(
                        titulo=raw.titulo,
                        empresa=raw.empresa,
                        url=raw.url,
                        fuente=fuente,
                        fecha_publicacion=raw.fecha_publicacion or now,
                        descripcion=raw.descripcion,
                    )
                )
            except ValueError:
                descartadas += 1  # una card mal formada no tumba el ciclo
        if descartadas:
            logger.info(
                "listings-descartados", extra={"fuente": fuente.value, "descartados": descartadas}
            )
        return entities
