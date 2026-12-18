from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any

logger = logging.getLogger("storage.events")


class DomainEventLogger:
    """
    Handler de eventos de dominio. PracticasAlert no usa broker: los eventos se
    registran como logs JSON estructurados (observabilidad). Si mañana se agrega
    un broker, aquí se traduciría el evento a un mensaje de integración.
    """

    async def on_event(self, event: Any) -> None:
        logger.info(type(event).__name__, extra={"evento": asdict(event)})
