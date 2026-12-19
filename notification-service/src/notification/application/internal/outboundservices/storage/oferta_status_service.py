from __future__ import annotations

from typing import Protocol


class OfertaStatusService(Protocol):
    """Cliente de storage-service: un microservicio no toca la base de otro."""

    async def mark_notified(self, oferta_id: str) -> None: ...
