"""Composition root de notification-service. Endpoints: POST /notify, GET /health."""

from __future__ import annotations

from fastapi import FastAPI

from notification.application.internal.commandservices.notification_command_service_impl import (
    NotificationCommandServiceImpl,
)
from notification.application.internal.eventhandlers.domain_event_logger import DomainEventLogger
from notification.application.internal.outboundservices.notifications.notifier import Notifier
from notification.application.internal.outboundservices.storage.oferta_status_service import (
    OfertaStatusService,
)
from notification.domain.model.events.digest_sent_event import DigestSentEvent
from notification.infrastructure.config.settings import Settings
from notification.infrastructure.logging import configure as configure_logging
from notification.infrastructure.notifications.telegram.telegram_notifier import TelegramNotifier
from notification.infrastructure.storage.http_oferta_status_service import (
    HttpOfertaStatusService,
)
from notification.interfaces.rest import exception_handlers
from notification.interfaces.rest.health_controller import router as health_router
from notification.interfaces.rest.notify_controller import router as notify_router
from notification.kernel.domain.event_dispatcher import EventDispatcher


def create_app(
    settings: Settings | None = None,
    notifier: Notifier | None = None,
    status_service: OfertaStatusService | None = None,
) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)

    notifier = notifier or TelegramNotifier(
        settings.telegram_bot_token, settings.telegram_chat_id, settings.telegram_timeout_seconds
    )
    status_service = status_service or HttpOfertaStatusService(
        settings.storage_service_url, settings.storage_timeout_seconds
    )
    dispatcher = EventDispatcher()
    dispatcher.register(DigestSentEvent, DomainEventLogger().on_event)

    app = FastAPI(title="PracticasAlert · notification-service", version="0.1.0")
    app.state.notification_command_service = NotificationCommandServiceImpl(
        notifier, status_service, dispatcher
    )
    exception_handlers.register(app)
    app.include_router(health_router)
    app.include_router(notify_router)
    return app


app = create_app()
