from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from storage.domain.model.commands.register_ofertas_command import NuevaOfertaData
from storage.domain.model.events.oferta_notified_event import OfertaNotifiedEvent
from storage.domain.model.events.oferta_registered_event import OfertaRegisteredEvent
from storage.domain.model.valueobjects.fuente import Fuente
from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.model.valueobjects.oferta_url import OfertaUrl
from storage.domain.model.valueobjects.score import Score
from storage.kernel.domain import AbstractDomainAggregateRoot


@dataclass
class Oferta(AbstractDomainAggregateRoot):
    id: OfertaId
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: OfertaUrl
    descripcion: str
    fuente: Fuente
    score: Score | None
    fecha_deteccion: datetime
    notificada: bool = False
    fecha_notificacion: datetime | None = None

    def __post_init__(self) -> None:
        if not self.titulo or not self.titulo.strip():
            raise ValueError("[Oferta] titulo cannot be empty")
        if len(self.titulo) > 512:
            raise ValueError("[Oferta] titulo must have at most 512 characters")
        if not self.empresa or not self.empresa.strip():
            raise ValueError("[Oferta] empresa cannot be empty")
        if len(self.empresa) > 256:
            raise ValueError("[Oferta] empresa must have at most 256 characters")
        if len(self.descripcion) > 10_000:
            raise ValueError("[Oferta] descripcion must have at most 10000 characters")
        if self.notificada and self.fecha_notificacion is None:
            raise ValueError("[Oferta] a notified oferta must have fecha_notificacion")

    # ---------- factory / restore ----------
    @classmethod
    def restore(
        cls,
        *,
        id: OfertaId,
        titulo: str,
        empresa: str,
        fecha_publicacion: datetime,
        url: OfertaUrl,
        descripcion: str,
        fuente: Fuente,
        score: Score | None,
        fecha_deteccion: datetime,
        notificada: bool,
        fecha_notificacion: datetime | None,
    ) -> Oferta:
        """Reconstruye desde persistencia. No registra eventos: cargar no es un hecho de negocio."""
        return cls(
            id=id,
            titulo=titulo,
            empresa=empresa,
            fecha_publicacion=fecha_publicacion,
            url=url,
            descripcion=descripcion,
            fuente=fuente,
            score=score,
            fecha_deteccion=fecha_deteccion,
            notificada=notificada,
            fecha_notificacion=fecha_notificacion,
        )

    @classmethod
    def register(cls, data: NuevaOfertaData, *, detected_at: datetime) -> Oferta:
        """Primera vez que el sistema ve la oferta. Sella ``fecha_deteccion`` y registra el evento."""
        oferta = cls(
            id=OfertaId(data.id),
            titulo=data.titulo.strip(),
            empresa=data.empresa.strip(),
            fecha_publicacion=data.fecha_publicacion,
            url=OfertaUrl(data.url),
            descripcion=data.descripcion or "",
            fuente=Fuente(data.fuente),
            score=Score(data.score) if data.score is not None else None,
            fecha_deteccion=detected_at,
        )
        oferta._register_event(
            OfertaRegisteredEvent(
                oferta_id=oferta.id.value,
                fuente=oferta.fuente.value,
                score=oferta.score.value if oferta.score else None,
                fecha_deteccion=detected_at,
            )
        )
        return oferta

    # ---------- comportamiento ----------
    def mark_as_notified(self, *, at: datetime) -> None:
        """
        Marca la oferta como enviada al candidato. Un reenvío desde el dashboard
        está permitido: actualiza ``fecha_notificacion`` y se registra como reenvío.
        """
        reenvio = self.notificada
        self.notificada = True
        self.fecha_notificacion = at
        self._register_event(
            OfertaNotifiedEvent(oferta_id=self.id.value, fecha_notificacion=at, reenvio=reenvio)
        )

    def latency_hours(self) -> float:
        """Horas entre la publicación en el portal y la detección (SLA objetivo: < 24 h)."""
        return max((self.fecha_deteccion - self.fecha_publicacion).total_seconds(), 0.0) / 3600.0
