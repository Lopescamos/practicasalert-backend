from __future__ import annotations

from dataclasses import replace
from datetime import timedelta

import pytest

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.events.oferta_notified_event import OfertaNotifiedEvent
from storage.domain.model.events.oferta_registered_event import OfertaRegisteredEvent


def test_register_stamps_detection_and_emits_event(nueva_oferta, now) -> None:
    oferta = Oferta.register(nueva_oferta, detected_at=now)

    assert oferta.fecha_deteccion == now
    assert oferta.notificada is False
    events = oferta.pull_events()
    assert len(events) == 1 and isinstance(events[0], OfertaRegisteredEvent)
    assert oferta.pull_events() == []


def test_register_rejects_empty_titulo(nueva_oferta, now) -> None:
    with pytest.raises(ValueError, match="titulo"):
        Oferta.register(replace(nueva_oferta, titulo="  "), detected_at=now)


def test_register_rejects_unknown_fuente(nueva_oferta, now) -> None:
    with pytest.raises(ValueError):
        Oferta.register(replace(nueva_oferta, fuente="linkedin"), detected_at=now)


def test_mark_as_notified_then_resend(nueva_oferta, now) -> None:
    oferta = Oferta.register(nueva_oferta, detected_at=now)
    oferta.pull_events()

    oferta.mark_as_notified(at=now)
    oferta.mark_as_notified(at=now + timedelta(hours=1))

    assert oferta.notificada is True
    assert oferta.fecha_notificacion == now + timedelta(hours=1)
    first, second = oferta.pull_events()
    assert isinstance(first, OfertaNotifiedEvent) and first.reenvio is False
    assert second.reenvio is True


def test_latency_hours(nueva_oferta, now) -> None:
    oferta = Oferta.register(nueva_oferta, detected_at=now)
    assert oferta.latency_hours() == pytest.approx(10.0)
