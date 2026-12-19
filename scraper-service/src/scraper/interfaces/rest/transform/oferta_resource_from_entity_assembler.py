from __future__ import annotations

from scraper.domain.model.entities.oferta_scrapeada import OfertaScrapeada
from scraper.interfaces.rest.resources.oferta_resources import OfertaInResource


class OfertaResourceFromEntityAssembler:
    @staticmethod
    def to_resource(oferta: OfertaScrapeada) -> OfertaInResource:
        return OfertaInResource(
            id=oferta.id.value,
            titulo=oferta.titulo,
            empresa=oferta.empresa,
            fecha_publicacion=oferta.fecha_publicacion,
            url=oferta.url.value,
            descripcion=oferta.descripcion,
            fuente=oferta.fuente,
            score=None,
        )
