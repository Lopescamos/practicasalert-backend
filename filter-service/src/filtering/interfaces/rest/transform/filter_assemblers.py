from __future__ import annotations

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria
from filtering.domain.model.commands.filter_ofertas_command import (
    FilterOfertasCommand,
    OfertaCandidataData,
)
from filtering.domain.model.entities.oferta_candidata import OfertaCandidata
from filtering.interfaces.rest.resources.filter_resources import (
    FilterConfigResource,
    FilterRequestResource,
)
from filtering.interfaces.rest.resources.oferta_resources import OfertaInResource


class FilterOfertasCommandFromResourceAssembler:
    @staticmethod
    def to_command(resource: FilterRequestResource) -> FilterOfertasCommand:
        return FilterOfertasCommand(
            ofertas=tuple(
                OfertaCandidataData(
                    id=o.id,
                    titulo=o.titulo,
                    empresa=o.empresa,
                    fecha_publicacion=o.fecha_publicacion,
                    url=str(o.url),
                    descripcion=o.descripcion,
                    fuente=o.fuente.value,
                )
                for o in resource.ofertas
            ),
            keywords=tuple(resource.keywords) if resource.keywords is not None else None,
            min_score=resource.min_score,
        )


class OfertaResourceFromEntityAssembler:
    @staticmethod
    def to_resource(oferta: OfertaCandidata) -> OfertaInResource:
        return OfertaInResource(
            id=oferta.id,
            titulo=oferta.titulo,
            empresa=oferta.empresa,
            fecha_publicacion=oferta.fecha_publicacion,
            url=oferta.url,
            descripcion=oferta.descripcion,
            fuente=oferta.fuente,
            score=oferta.score.value if oferta.score else None,
        )


class FilterConfigResourceAssembler:
    @staticmethod
    def to_resource(criteria: FilterCriteria) -> FilterConfigResource:
        return FilterConfigResource(
            keywords=[k.value for k in criteria.keywords], min_score=criteria.min_score.value
        )
