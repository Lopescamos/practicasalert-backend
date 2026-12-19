from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime

from notification.application.internal.notifications.digest_message_composer import (
    DigestMessageComposer,
)
from notification.application.internal.outboundservices.notifications.notifier import Notifier
from notification.application.internal.outboundservices.storage.oferta_status_service import (
    OfertaStatusService,
)
from notification.domain.model.aggregates.notification_digest import NotificationDigest
from notification.domain.model.commands.notify_ofertas_command import NotifyOfertasCommand
from notification.domain.model.valueobjects.notification_receipt import NotificationReceipt
from notification.kernel.application.result import ApplicationError, Failure, Result, Success
from notification.kernel.domain.event_dispatcher import EventDispatcher
from notification.kernel.time import utc_now

logger = logging.getLogger(__name__)


class NotificationCommandServiceImpl:
    def __init__(
        self,
        notifier: Notifier,
        status_service: OfertaStatusService,
        dispatcher: EventDispatcher,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._notifier = notifier
        self._status_service = status_service
        self._dispatcher = dispatcher
        self._clock = clock

    async def notify(
        self, command: NotifyOfertasCommand
    ) -> Result[NotificationReceipt, ApplicationError]:
        if not self._notifier.is_configured():
            return Failure(
                ApplicationError.unavailable(
                    "telegram", "TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID no configurados"
                )
            )
        try:
            digest = NotificationDigest.prepare(command)
        except ValueError as exc:
            return Failure(ApplicationError.validation_error("oferta", str(exc)))

        try:
            response = await self._notifier.send(DigestMessageComposer.compose(digest))
        except Exception as exc:  # noqa: BLE001
            return Failure(ApplicationError.unavailable("telegram", str(exc)))

        # Marcar en storage es best-effort: el mensaje ya salió, no se revierte.
        no_marcadas: list[str] = []
        for oferta in digest.ofertas:
            try:
                await self._status_service.mark_notified(oferta.id)
            except Exception as exc:  # noqa: BLE001
                no_marcadas.append(oferta.id)
                logger.warning(
                    "marcar-notificada-fallo", extra={"oferta_id": oferta.id, "error": str(exc)}
                )

        digest.mark_sent(self._clock())
        for event in digest.pull_events():
            await self._dispatcher.dispatch(event)
        return Success(
            NotificationReceipt(
                enviadas=len(digest.ofertas), no_marcadas=no_marcadas, telegram_response=response
            )
        )
