from __future__ import annotations

from notification.domain.model.commands.notify_ofertas_command import (
    NotifyOfertasCommand,
    OfertaNotificableData,
)
from notification.domain.model.valueobjects.notification_receipt import NotificationReceipt
from notification.interfaces.rest.resources.notify_resources import (
    NotifyRequestResource,
    NotifyResponseResource,
)


class NotifyOfertasCommandFromResourceAssembler:
    @staticmethod
    def to_command(resource: NotifyRequestResource) -> NotifyOfertasCommand:
        return NotifyOfertasCommand(
            ofertas=tuple(
                OfertaNotificableData(
                    id=o.id, titulo=o.titulo, empresa=o.empresa, url=str(o.url), score=o.score
                )
                for o in resource.ofertas
            )
        )


class NotifyResponseResourceAssembler:
    @staticmethod
    def to_resource(receipt: NotificationReceipt) -> NotifyResponseResource:
        return NotifyResponseResource(
            enviadas=receipt.enviadas,
            no_marcadas=receipt.no_marcadas,
            telegram_response=receipt.telegram_response,
        )
