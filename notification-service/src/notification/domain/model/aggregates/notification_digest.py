from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from notification.domain.model.commands.notify_ofertas_command import NotifyOfertasCommand
from notification.domain.model.entities.oferta_notificable import OfertaNotificable
from notification.domain.model.events.digest_sent_event import DigestSentEvent
from notification.domain.model.valueobjects.score import Score
from notification.kernel.domain import AbstractDomainAggregateRoot


@dataclass
class NotificationDigest(AbstractDomainAggregateRoot):
    """
    Resumen que recibe el candidato en un ciclo. Regla: se muestran como máximo
    ``MAX_VISIBLE`` ofertas (tope de 4096 caracteres de Telegram); el resto se resume
    como "y N más".
    """

    MAX_VISIBLE = 10

    ofertas: tuple[OfertaNotificable, ...]
    sent_at: datetime | None = None

    @classmethod
    def prepare(cls, command: NotifyOfertasCommand) -> NotificationDigest:
        return cls(
            ofertas=tuple(
                OfertaNotificable(
                    id=o.id,
                    titulo=o.titulo,
                    empresa=o.empresa,
                    url=o.url,
                    score=Score(o.score) if o.score is not None else None,
                )
                for o in command.ofertas
            )
        )

    @property
    def is_empty(self) -> bool:
        return not self.ofertas

    @property
    def visibles(self) -> tuple[OfertaNotificable, ...]:
        return self.ofertas[: self.MAX_VISIBLE]

    @property
    def restantes(self) -> int:
        return max(len(self.ofertas) - self.MAX_VISIBLE, 0)

    def mark_sent(self, at: datetime) -> None:
        if self.sent_at is not None:
            raise ValueError("[NotificationDigest] digest was already sent")
        self.sent_at = at
        self._register_event(
            DigestSentEvent(
                total_ofertas=len(self.ofertas), visibles=len(self.visibles), sent_at=at
            )
        )
