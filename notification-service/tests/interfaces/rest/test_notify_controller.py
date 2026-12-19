from __future__ import annotations

from fastapi.testclient import TestClient

from notification.main import create_app
from tests.conftest import FakeNotifier, FakeStatusService

BODY = {
    "ofertas": [
        {
            "id": "a",
            "titulo": "Practicante",
            "empresa": "Acme",
            "fecha_publicacion": "2026-12-18T05:00:00Z",
            "url": "https://x.pe/a",
            "descripcion": "",
            "fuente": "practicas_pe",
            "score": 0.8,
        }
    ]
}


def test_notify_ok() -> None:
    app = create_app(notifier=FakeNotifier(), status_service=FakeStatusService())
    with TestClient(app) as client:
        body = client.post("/notify", json=BODY).json()
    assert body == {
        "status": "ok",
        "enviadas": 1,
        "no_marcadas": [],
        "telegram_response": {"ok": True},
    }


def test_notify_without_telegram_config_is_503() -> None:
    app = create_app(notifier=FakeNotifier(configured=False), status_service=FakeStatusService())
    with TestClient(app) as client:
        response = client.post("/notify", json=BODY)
    assert response.status_code == 503
    assert "TELEGRAM_BOT_TOKEN" in response.json()["error"]
