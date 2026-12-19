from __future__ import annotations

from typing import Any, Protocol


class Notifier(Protocol):
    """Canal hacia el candidato (hoy Telegram)."""

    def is_configured(self) -> bool: ...

    async def send(self, text: str) -> dict[str, Any]: ...
