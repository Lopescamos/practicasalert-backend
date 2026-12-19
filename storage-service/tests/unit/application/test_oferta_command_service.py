from __future__ import annotations

from dataclasses import replace

from storage.application.internal.commandservices.oferta_command_service_impl import (
    OfertaCommandServiceImpl,
)
from storage.domain.model.commands.mark_oferta_notified_command import (
    MarkOfertaNotifiedCommand,
)
from storage.domain.model.commands.register_ofertas_command import RegisterOfertasCommand
from storage.kernel.application.result import Failure, Success
from tests.conftest import make_data
from tests.unit.application.fakes.fakes import FakeOfertaRepository, fake_session_factory


def _service(repo: FakeOfertaRepository, clock) -> OfertaCommandServiceImpl:
    return OfertaCommandServiceImpl(fake_session_factory, lambda _s: repo, clock)


async def test_register_new_is_idempotent(clock) -> None:
    repo = FakeOfertaRepository()
    service = _service(repo, clock)
    command = RegisterOfertasCommand(ofertas=(make_data(1), make_data(2)))

    first = await service.register_new(command)
    second = await service.register_new(command)

    assert isinstance(first, Success) and len(first.value) == 2
    assert isinstance(second, Success) and second.value == []
    assert len(repo.items) == 2


async def test_register_new_deduplicates_within_batch(clock) -> None:
    repo = FakeOfertaRepository()
    data = make_data(1)
    result = await _service(repo, clock).register_new(RegisterOfertasCommand(ofertas=(data, data)))
    assert isinstance(result, Success) and len(result.value) == 1


async def test_register_new_returns_validation_error(clock) -> None:
    bad = replace(make_data(1), url="ftp://x")
    result = await _service(FakeOfertaRepository(), clock).register_new(
        RegisterOfertasCommand(ofertas=(bad,))
    )
    assert isinstance(result, Failure) and result.error.code == "validation_error"


async def test_mark_notified_not_found(clock) -> None:
    result = await _service(FakeOfertaRepository(), clock).mark_notified(
        MarkOfertaNotifiedCommand(oferta_id="no-existe")
    )
    assert isinstance(result, Failure) and result.error.code == "not_found"


async def test_mark_notified_updates_aggregate(clock, now) -> None:
    repo = FakeOfertaRepository()
    service = _service(repo, clock)
    await service.register_new(RegisterOfertasCommand(ofertas=(make_data(1),)))

    result = await service.mark_notified(MarkOfertaNotifiedCommand(oferta_id="id-001"))

    assert isinstance(result, Success)
    assert repo.items["id-001"].notificada is True
    assert repo.items["id-001"].fecha_notificacion == now
