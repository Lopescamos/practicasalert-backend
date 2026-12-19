from __future__ import annotations

from typing import Any

import httpx


class TelegramNotifier:
    """Transporte: Bot API ``sendMessage`` en Markdown."""

    API = "https://api.telegram.org"

    def __init__(self, token: str, chat_id: str, timeout: float = 10.0) -> None:
        self._token = token
        self._chat_id = chat_id
        self._timeout = timeout

    def is_configured(self) -> bool:
        return bool(self._token and self._chat_id)

    async def send(self, text: str) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                f"{self.API}/bot{self._token}/sendMessage",
                json={
                    "chat_id": self._chat_id,
                    "text": text,
                    "parse_mode": "Markdown",
                    "disable_web_page_preview": True,
                },
            )
            response.raise_for_status()
            return response.json()
