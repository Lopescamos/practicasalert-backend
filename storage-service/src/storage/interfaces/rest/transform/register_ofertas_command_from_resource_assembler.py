from __future__ import annotations

from storage.domain.model.commands.register_ofertas_command import (
    NuevaOfertaData,
    RegisterOfertasCommand,
)
from storage.interfaces.rest.resources.oferta_resources import SaveRequestResource


class RegisterOfertasCommandFromResourceAssembler:
    @staticmethod
    def to_command(resource: SaveRequestResource) -> RegisterOfertasCommand:
        return RegisterOfertasCommand(
            ofertas=tuple(
                NuevaOfertaData(
                    id=o.id,
                    titulo=o.titulo,
                    empresa=o.empresa,
                    fecha_publicacion=o.fecha_publicacion,
                    url=str(o.url),
                    descripcion=o.descripcion,
                    fuente=o.fuente.value,
                    score=o.score,
                )
                for o in resource.ofertas
            )
        )
