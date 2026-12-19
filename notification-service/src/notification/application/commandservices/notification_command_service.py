from __future__ import annotations

from typing import Protocol

from notification.domain.model.commands.notify_ofertas_command import NotifyOfertasCommand
from notification.domain.model.valueobjects.notification_receipt import NotificationReceipt
from notification.kernel.application.result import ApplicationError, Result


class NotificationCommandService(Protocol):
    async def notify(
        self, command: NotifyOfertasCommand
    ) -> Result[NotificationReceipt, ApplicationError]: ...
