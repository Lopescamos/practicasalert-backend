from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any

logger = logging.getLogger("notification.events")


class DomainEventLogger:
    async def on_event(self, event: Any) -> None:
        logger.info(type(event).__name__, extra={"evento": asdict(event)})
