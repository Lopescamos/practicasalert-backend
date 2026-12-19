from __future__ import annotations

from typing import Protocol

from filtering.domain.model.commands.filter_ofertas_command import FilterOfertasCommand
from filtering.domain.model.entities.oferta_candidata import OfertaCandidata
from filtering.kernel.application.result import ApplicationError, Result


class FilterCommandService(Protocol):
    async def filter(
        self, command: FilterOfertasCommand
    ) -> Result[list[OfertaCandidata], ApplicationError]: ...
