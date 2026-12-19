from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from filtering.infrastructure.config.settings import Settings
from filtering.main import create_app


@pytest.fixture
def client():
    settings = Settings(filter_keywords=["python", "sql"], filter_min_score=0.5)
    with TestClient(create_app(settings)) as c:
        yield c


def _oferta(n: int, titulo: str) -> dict:
    return {
        "id": f"id-{n}",
        "titulo": titulo,
        "empresa": "Acme",
        "fecha_publicacion": "2026-12-18T05:00:00Z",
        "url": f"https://x.pe/{n}",
        "descripcion": "",
        "fuente": "bumeran",
        "score": None,
    }


def test_filter_returns_relevant_offers_with_score(client) -> None:
    body = {
        "ofertas": [
            _oferta(1, "Practicante Python"),
            _oferta(2, "Ventas"),
            _oferta(3, "Python SQL"),
        ]
    }
    result = client.post("/filter", json=body).json()
    assert [(o["id"], o["score"]) for o in result] == [("id-3", 1.0), ("id-1", 0.5)]


def test_filter_overrides(client) -> None:
    body = {"ofertas": [_oferta(1, "Ventas")], "keywords": ["ventas"], "min_score": 1.0}
    assert client.post("/filter", json=body).json()[0]["score"] == 1.0


def test_config(client) -> None:
    assert client.get("/config").json() == {"keywords": ["python", "sql"], "min_score": 0.5}


def test_csv_keywords_from_env(monkeypatch) -> None:
    monkeypatch.setenv("FILTER_KEYWORDS", "Python, SQL ,etl")
    assert Settings().filter_keywords == ["Python", "SQL", "etl"]


def test_invalid_body_uses_error_format(client) -> None:
    response = client.post("/filter", json={"ofertas": [], "extra": True})
    assert response.status_code == 422 and "error" in response.json()
