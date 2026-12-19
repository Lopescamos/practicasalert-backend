from __future__ import annotations

import httpx
import respx

from notification.infrastructure.notifications.telegram.telegram_notifier import TelegramNotifier
from notification.infrastructure.storage.http_oferta_status_service import (
    HttpOfertaStatusService,
)


@respx.mock
async def test_telegram_notifier_posts_markdown() -> None:
    route = respx.post("https://api.telegram.org/botTOKEN/sendMessage").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    assert await TelegramNotifier("TOKEN", "123").send("*hola*") == {"ok": True}
    assert route.calls.last.request.content and b"Markdown" in route.calls.last.request.content


@respx.mock
async def test_status_service_calls_storage() -> None:
    route = respx.post("http://storage:8003/ofertas/abc/notificada").mock(
        return_value=httpx.Response(200, json={"status": "ok", "oferta_id": "abc"})
    )
    await HttpOfertaStatusService("http://storage:8003/").mark_notified("abc")
    assert route.called
