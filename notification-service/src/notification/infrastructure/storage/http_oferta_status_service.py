from __future__ import annotations

import httpx


class HttpOfertaStatusService:
    """Adaptador HTTP hacia ``POST /ofertas/{id}/notificada`` de storage-service."""

    def __init__(self, base_url: str, timeout: float = 5.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    async def mark_notified(self, oferta_id: str) -> None:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(f"{self._base_url}/ofertas/{oferta_id}/notificada")
            response.raise_for_status()
