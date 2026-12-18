from __future__ import annotations

from typing import Protocol

from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.commands.mark_oferta_notified_command import (
    MarkOfertaNotifiedCommand,
)
from storage.domain.model.commands.register_ofertas_command import RegisterOfertasCommand
from storage.kernel.application.result import ApplicationError, Result


class OfertaCommandService(Protocol):
    async def register_new(
        self, command: RegisterOfertasCommand
    ) -> Result[list[Oferta], ApplicationError]:
        """Persiste solo las ofertas cuyo id no existe. Repetir el mismo lote devuelve ``[]``."""
        ...

    async def mark_notified(
        self, command: MarkOfertaNotifiedCommand
    ) -> Result[str, ApplicationError]: ...
