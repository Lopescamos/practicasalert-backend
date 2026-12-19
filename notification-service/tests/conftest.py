from __future__ import annotations

from typing import Any


class FakeNotifier:
    def __init__(self, configured: bool = True, error: Exception | None = None) -> None:
        self.configured = configured
        self.error = error
        self.sent: list[str] = []

    def is_configured(self) -> bool:
        return self.configured

    async def send(self, text: str) -> dict[str, Any]:
        if self.error:
            raise self.error
        self.sent.append(text)
        return {"ok": True}


class FakeStatusService:
    def __init__(self, failing: set[str] | None = None) -> None:
        self.marked: list[str] = []
        self.failing = failing or set()

    async def mark_notified(self, oferta_id: str) -> None:
        if oferta_id in self.failing:
            raise RuntimeError("storage caído")
        self.marked.append(oferta_id)
