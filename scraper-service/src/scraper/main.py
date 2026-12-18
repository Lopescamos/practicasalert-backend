"""Composition root de scraper-service. Endpoints: GET /scrape, GET /health."""

from __future__ import annotations

from collections.abc import Sequence

from fastapi import FastAPI

from scraper.application.internal.commandservices.scrape_command_service_impl import (
    ScrapeCommandServiceImpl,
)
from scraper.application.internal.eventhandlers.domain_event_logger import DomainEventLogger
from scraper.application.internal.outboundservices.sources.oferta_source import OfertaSource
from scraper.domain.model.events.scrape_completed_event import ScrapeCompletedEvent
from scraper.infrastructure.config.settings import Settings
from scraper.infrastructure.logging import configure as configure_logging
from scraper.infrastructure.sources.bumeran.bumeran_source import BumeranSource
from scraper.infrastructure.sources.http_client import client_factory
from scraper.infrastructure.sources.practicas_pe.practicas_pe_source import PracticasPeSource
from scraper.interfaces.rest import exception_handlers
from scraper.interfaces.rest.health_controller import router as health_router
from scraper.interfaces.rest.scrape_controller import router as scrape_router
from scraper.kernel.domain.event_dispatcher import EventDispatcher


def create_app(
    settings: Settings | None = None, sources: Sequence[OfertaSource] | None = None
) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)

    if sources is None:
        factory = client_factory(settings)
        sources = [
            PracticasPeSource(settings.scraper_practicas_pe_url, factory),
            BumeranSource(settings.scraper_bumeran_url, factory),
        ]
    dispatcher = EventDispatcher()
    dispatcher.register(ScrapeCompletedEvent, DomainEventLogger().on_event)

    app = FastAPI(title="PracticasAlert · scraper-service", version="0.1.0")
    app.state.scrape_command_service = ScrapeCommandServiceImpl(sources, dispatcher)
    exception_handlers.register(app)
    app.include_router(health_router)
    app.include_router(scrape_router)
    return app


app = create_app()
