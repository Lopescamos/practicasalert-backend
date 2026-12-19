from __future__ import annotations

from collections import defaultdict
from collections.abc import Awaitable, Callable
from typing import Any

Handler = Callable[[Any], Awaitable[None]]


class EventDispatcher:
    """Despacha eventos de dominio a los handlers registrados por tipo."""

    def __init__(self) -> None:
        self._handlers: dict[type, list[Handler]] = defaultdict(list)

    def register(self, event_type: type, handler: Handler) -> None:
        self._handlers[event_type].append(handler)

    async def dispatch(self, event: Any) -> None:
        for handler in self._handlers.get(type(event), []):
            await handler(event)
