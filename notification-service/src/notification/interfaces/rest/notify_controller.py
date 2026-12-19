from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from notification.application.commandservices.notification_command_service import (
    NotificationCommandService,
)
from notification.interfaces.rest.exception_handlers import raise_from_error
from notification.interfaces.rest.resources.notify_resources import (
    NotifyRequestResource,
    NotifyResponseResource,
)
from notification.interfaces.rest.transform.notify_assemblers import (
    NotifyOfertasCommandFromResourceAssembler as CommandMapper,
)
from notification.interfaces.rest.transform.notify_assemblers import (
    NotifyResponseResourceAssembler as ResponseMapper,
)
from notification.kernel.application.result import Failure

router = APIRouter(tags=["notify"])


def _service(request: Request) -> NotificationCommandService:
    return request.app.state.notification_command_service


@router.post(
    "/notify", response_model=NotifyResponseResource, summary="Envía el digest por Telegram"
)
async def notify(
    body: NotifyRequestResource, service: NotificationCommandService = Depends(_service)
) -> NotifyResponseResource:
    result = await service.notify(CommandMapper.to_command(body))
    if isinstance(result, Failure):
        raise_from_error(result.error)
    return ResponseMapper.to_resource(result.value)
