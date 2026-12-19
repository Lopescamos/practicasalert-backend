from __future__ import annotations

from notification.application.internal.commandservices.notification_command_service_impl import (
    NotificationCommandServiceImpl,
)
from notification.domain.model.commands.notify_ofertas_command import (
    NotifyOfertasCommand,
    OfertaNotificableData,
)
from notification.kernel.application.result import Failure, Success
from notification.kernel.domain.event_dispatcher import EventDispatcher
from tests.conftest import FakeNotifier, FakeStatusService

COMMAND = NotifyOfertasCommand(
    ofertas=(
        OfertaNotificableData(id="a", titulo="A", empresa="X", url="https://x.pe/a", score=None),
        OfertaNotificableData(id="b", titulo="B", empresa="X", url="https://x.pe/b", score=0.9),
    )
)


async def test_sends_and_marks_each_offer() -> None:
    notifier, status = FakeNotifier(), FakeStatusService()
    result = await NotificationCommandServiceImpl(notifier, status, EventDispatcher()).notify(
        COMMAND
    )
    assert isinstance(result, Success) and result.value.enviadas == 2
    assert status.marked == ["a", "b"] and len(notifier.sent) == 1


async def test_storage_failure_is_best_effort() -> None:
    result = await NotificationCommandServiceImpl(
        FakeNotifier(), FakeStatusService(failing={"b"}), EventDispatcher()
    ).notify(COMMAND)
    assert isinstance(result, Success) and result.value.no_marcadas == ["b"]


async def test_unconfigured_telegram_is_unavailable() -> None:
    result = await NotificationCommandServiceImpl(
        FakeNotifier(configured=False), FakeStatusService(), EventDispatcher()
    ).notify(COMMAND)
    assert isinstance(result, Failure) and result.error.code == "unavailable"


async def test_telegram_error_does_not_mark_offers() -> None:
    status = FakeStatusService()
    result = await NotificationCommandServiceImpl(
        FakeNotifier(error=RuntimeError("429")), status, EventDispatcher()
    ).notify(COMMAND)
    assert isinstance(result, Failure) and status.marked == []
