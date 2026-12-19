"""
Composition root de storage-service.

Endpoints:
- GET  /health                    — proceso + PostgreSQL
- POST /check                     — idempotencia: qué ids ya existen
- POST /save                      — persiste solo las ofertas nuevas
- GET  /ofertas                   — lista con filtros
- POST /ofertas/{id}/notificada   — marca una oferta como notificada
- POST /runs | GET /runs          — ejecuciones del pipeline
- GET  /kpis                      — KPIs para el dashboard
"""

from __future__ import annotations

from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any

from fastapi import FastAPI

from storage.application.internal.commandservices.oferta_command_service_impl import (
    OfertaCommandServiceImpl,
)
from storage.application.internal.commandservices.pipeline_run_command_service_impl import (
    PipelineRunCommandServiceImpl,
)
from storage.application.internal.eventhandlers.domain_event_logger import DomainEventLogger
from storage.application.internal.queryservices.dashboard_query_service_impl import (
    DashboardQueryServiceImpl,
)
from storage.application.internal.queryservices.oferta_query_service_impl import (
    OfertaQueryServiceImpl,
)
from storage.application.internal.queryservices.pipeline_run_query_service_impl import (
    PipelineRunQueryServiceImpl,
)
from storage.domain.model.events.oferta_notified_event import OfertaNotifiedEvent
from storage.domain.model.events.oferta_registered_event import OfertaRegisteredEvent
from storage.domain.model.events.pipeline_run_registered_event import (
    PipelineRunRegisteredEvent,
)
from storage.infrastructure.config.settings import Settings
from storage.infrastructure.logging import configure as configure_logging
from storage.infrastructure.persistence.repositories.oferta_repository_impl import (
    OfertaRepositoryImpl,
)
from storage.infrastructure.persistence.repositories.pipeline_run_repository_impl import (
    PipelineRunRepositoryImpl,
)
from storage.infrastructure.persistence.session import Base, build_engine, build_session_factory
from storage.interfaces.rest import exception_handlers
from storage.interfaces.rest.health_controller import router as health_router
from storage.interfaces.rest.kpis_controller import router as kpis_router
from storage.interfaces.rest.ofertas_controller import router as ofertas_router
from storage.interfaces.rest.runs_controller import router as runs_router
from storage.kernel.domain.event_dispatcher import EventDispatcher
from storage.kernel.time import utc_now


def _build_dispatcher() -> EventDispatcher:
    dispatcher = EventDispatcher()
    event_logger = DomainEventLogger()
    for event_type in (OfertaRegisteredEvent, OfertaNotifiedEvent, PipelineRunRegisteredEvent):
        dispatcher.register(event_type, event_logger.on_event)
    return dispatcher


def create_app(
    settings: Settings | None = None, clock: Callable[[], datetime] = utc_now
) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)

    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)
    dispatcher = _build_dispatcher()

    def oferta_repository(session: Any) -> OfertaRepositoryImpl:
        return OfertaRepositoryImpl(session, dispatcher)

    def run_repository(session: Any) -> PipelineRunRepositoryImpl:
        return PipelineRunRepositoryImpl(session, dispatcher)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        if settings.auto_create_schema:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
        try:
            yield
        finally:
            await engine.dispose()

    app = FastAPI(
        title="PracticasAlert · storage-service",
        version="0.1.0",
        summary="Persistencia idempotente de ofertas y métricas del pipeline",
        lifespan=lifespan,
    )
    app.state.engine = engine
    app.state.oferta_command_service = OfertaCommandServiceImpl(
        session_factory, oferta_repository, clock
    )
    app.state.oferta_query_service = OfertaQueryServiceImpl(session_factory, oferta_repository)
    app.state.pipeline_run_command_service = PipelineRunCommandServiceImpl(
        session_factory, run_repository
    )
    app.state.pipeline_run_query_service = PipelineRunQueryServiceImpl(
        session_factory, run_repository
    )
    app.state.dashboard_query_service = DashboardQueryServiceImpl(
        session_factory, oferta_repository, run_repository, clock
    )

    exception_handlers.register(app)
    app.include_router(health_router)
    app.include_router(ofertas_router)
    app.include_router(runs_router)
    app.include_router(kpis_router)
    return app


app = create_app()
