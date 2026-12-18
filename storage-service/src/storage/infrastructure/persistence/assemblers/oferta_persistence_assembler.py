from __future__ import annotations

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.valueobjects.fuente import Fuente
from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.model.valueobjects.oferta_url import OfertaUrl
from storage.domain.model.valueobjects.score import Score
from storage.infrastructure.persistence.assemblers.datetime_utils import aware
from storage.infrastructure.persistence.entities.oferta_persistence_entity import (
    OfertaPersistenceEntity,
)


class OfertaPersistenceAssembler:
    @staticmethod
    def to_domain(entity: OfertaPersistenceEntity) -> Oferta:
        return Oferta.restore(
            id=OfertaId(entity.id),
            titulo=entity.titulo,
            empresa=entity.empresa,
            fecha_publicacion=aware(entity.fecha_publicacion),
            url=OfertaUrl(entity.url),
            descripcion=entity.descripcion or "",
            fuente=Fuente(entity.fuente),
            score=Score(entity.score) if entity.score is not None else None,
            fecha_deteccion=aware(entity.fecha_deteccion),
            notificada=entity.notificada,
            fecha_notificacion=aware(entity.fecha_notificacion),
        )

    @staticmethod
    def to_row(oferta: Oferta) -> dict:
        return {
            "id": oferta.id.value,
            "url": oferta.url.value,
            "titulo": oferta.titulo,
            "empresa": oferta.empresa,
            "fecha_publicacion": oferta.fecha_publicacion,
            "descripcion": oferta.descripcion,
            "fuente": oferta.fuente.value,
            "score": oferta.score.value if oferta.score else None,
            "fecha_deteccion": oferta.fecha_deteccion,
            "notificada": oferta.notificada,
            "fecha_notificacion": oferta.fecha_notificacion,
        }

    @classmethod
    def to_persistence(cls, oferta: Oferta) -> OfertaPersistenceEntity:
        return OfertaPersistenceEntity(**cls.to_row(oferta))
