from __future__ import annotations

from fastapi.testclient import TestClient

from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.main import create_app
from tests.conftest import FakeSource, listing


def test_scrape_returns_oferta_in_contract() -> None:
    app = create_app(
        sources=[
            FakeSource(Fuente.PRACTICAS_PE, [listing(1)]),
            FakeSource(Fuente.BUMERAN, error=RuntimeError("503")),
        ]
    )
    with TestClient(app) as client:
        response = client.get("/scrape")
    assert response.status_code == 200
    (oferta,) = response.json()
    assert set(oferta) == {
        "id",
        "titulo",
        "empresa",
        "fecha_publicacion",
        "url",
        "descripcion",
        "fuente",
        "score",
    }
    assert oferta["fuente"] == "practicas_pe" and oferta["score"] is None
    assert response.headers["X-Fuentes-Fallidas"] == "bumeran"


def test_health() -> None:
    with TestClient(create_app(sources=[])) as client:
        assert client.get("/health").json() == {"service": "scraper-service", "status": "ok"}
