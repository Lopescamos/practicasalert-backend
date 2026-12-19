"""Composition root de filter-service. Endpoints: POST /filter, GET /config, GET /health."""

from __future__ import annotations

from fastapi import FastAPI

from filtering.application.internal.commandservices.filter_command_service_impl import (
    FilterCommandServiceImpl,
)
from filtering.application.internal.queryservices.filter_criteria_query_service_impl import (
    FilterCriteriaQueryServiceImpl,
)
from filtering.infrastructure.config.settings import Settings
from filtering.infrastructure.criteria.settings_filter_criteria_repository import (
    SettingsFilterCriteriaRepository,
)
from filtering.infrastructure.logging import configure as configure_logging
from filtering.interfaces.rest import exception_handlers
from filtering.interfaces.rest.filter_controller import router as filter_router
from filtering.interfaces.rest.health_controller import router as health_router


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)
    criteria_repository = SettingsFilterCriteriaRepository(settings)

    app = FastAPI(title="PracticasAlert · filter-service", version="0.1.0")
    app.state.filter_command_service = FilterCommandServiceImpl(criteria_repository)
    app.state.filter_criteria_query_service = FilterCriteriaQueryServiceImpl(criteria_repository)
    exception_handlers.register(app)
    app.include_router(health_router)
    app.include_router(filter_router)
    return app


app = create_app()
