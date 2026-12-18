from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any

logger = logging.getLogger("scraper.events")


class DomainEventLogger:
    """Publica los eventos de dominio como logs JSON (no hay broker en PracticasAlert)."""

    async def on_event(self, event: Any) -> None:
        logger.info(type(event).__name__, extra={"evento": asdict(event)})
