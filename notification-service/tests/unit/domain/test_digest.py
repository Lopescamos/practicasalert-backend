from __future__ import annotations

from datetime import UTC, datetime

import pytest

from notification.application.internal.notifications.digest_message_composer import (
    DigestMessageComposer,
)
from notification.domain.model.aggregates.notification_digest import NotificationDigest
from notification.domain.model.commands.notify_ofertas_command import (
    NotifyOfertasCommand,
    OfertaNotificableData,
)

NOW = datetime(2026, 12, 18, tzinfo=UTC)


def _command(n: int) -> NotifyOfertasCommand:
    return NotifyOfertasCommand(
        ofertas=tuple(
            OfertaNotificableData(
                id=f"id-{i}",
                titulo=f"Oferta {i}",
                empresa="Acme",
                url=f"https://x.pe/{i}",
                score=0.75,
            )
            for i in range(n)
        )
    )


def test_digest_caps_visible_offers() -> None:
    digest = NotificationDigest.prepare(_command(12))
    assert len(digest.visibles) == 10 and digest.restantes == 2
    text = DigestMessageComposer.compose(digest)
    assert text.startswith("*PracticasAlert* — 12 ofertas nuevas")
    assert "(score 0.75)" in text and "_y 2 más…_" in text


def test_empty_digest_message() -> None:
    assert DigestMessageComposer.compose(NotificationDigest.prepare(_command(0))) == (
        "No hay ofertas nuevas en este ciclo."
    )


def test_digest_cannot_be_sent_twice() -> None:
    digest = NotificationDigest.prepare(_command(1))
    digest.mark_sent(NOW)
    assert len(digest.pull_events()) == 1
    with pytest.raises(ValueError):
        digest.mark_sent(NOW)
