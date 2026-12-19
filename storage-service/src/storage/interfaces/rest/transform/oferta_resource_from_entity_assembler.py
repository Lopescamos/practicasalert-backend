from __future__ import annotations

from storage.domain.model.aggregates.oferta import Oferta
from storage.interfaces.rest.resources.oferta_resources import OfertaResource


class OfertaResourceFromEntityAssembler:
    @staticmethod
    def to_resource(oferta: Oferta) -> OfertaResource:
        return OfertaResource(
            id=oferta.id.value,
            titulo=oferta.titulo,
            empresa=oferta.empresa,
            fecha_publicacion=oferta.fecha_publicacion,
            url=oferta.url.value,
            descripcion=oferta.descripcion,
            fuente=oferta.fuente,
            score=oferta.score.value if oferta.score else None,
            fecha_deteccion=oferta.fecha_deteccion,
            notificada=oferta.notificada,
            fecha_notificacion=oferta.fecha_notificacion,
        )
