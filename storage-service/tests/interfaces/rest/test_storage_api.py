"""Controllers + persistencia real sobre SQLite en memoria (aiosqlite)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from storage.infrastructure.config.settings import Settings
from storage.main import create_app
from tests.conftest import NOW


@pytest.fixture
def client() -> Iterator[TestClient]:
    settings = Settings(database_url="sqlite+aiosqlite:///:memory:", auto_create_schema=True)
    with TestClient(create_app(settings, clock=lambda: NOW)) as c:
        yield c


def _oferta(n: int, score: float = 0.8) -> dict:
    return {
        "id": f"id-{n}",
        "titulo": f"Practicante Python {n}",
        "empresa": "Acme",
        "fecha_publicacion": "2026-12-18T05:00:00Z",
        "url": f"https://www.practicas.pe/oferta/{n}",
        "descripcion": "",
        "fuente": "practicas_pe",
        "score": score,
    }


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {
        "service": "storage-service",
        "status": "ok",
        "db": True,
    }


def test_save_is_idempotent_and_check_reflects_it(client: TestClient) -> None:
    body = {"ofertas": [_oferta(1), _oferta(2)]}
    first = client.post("/save", json=body).json()
    second = client.post("/save", json=body).json()
    assert first["guardadas"] == 2
    assert second == {"guardadas": 0, "ofertas": []}

    check = client.post("/check", json={"ids": ["id-3", "id-1"]}).json()
    assert check == {"nuevos": ["id-3"], "existentes": ["id-1"]}


def test_list_and_filters(client: TestClient) -> None:
    client.post("/save", json={"ofertas": [_oferta(1, 0.9), _oferta(2, 0.3)]})
    assert len(client.get("/ofertas").json()) == 2
    assert [o["id"] for o in client.get("/ofertas", params={"min_score": 0.5}).json()] == ["id-1"]
    assert client.get("/ofertas", params={"search": "python 2"}).json()[0]["id"] == "id-2"


def test_mark_notificada(client: TestClient) -> None:
    client.post("/save", json={"ofertas": [_oferta(1)]})
    assert client.post("/ofertas/id-1/notificada").json() == {"status": "ok", "oferta_id": "id-1"}
    assert client.get("/ofertas", params={"solo_notificadas": True}).json()[0]["notificada"] is True

    missing = client.post("/ofertas/nope/notificada")
    assert missing.status_code == 404
    assert "error" in missing.json()


def test_extra_fields_are_rejected_with_error_format(client: TestClient) -> None:
    response = client.post("/save", json={"ofertas": [{**_oferta(1), "extra": 1}]})
    assert response.status_code == 422
    assert response.json()["error"]


def test_runs_and_kpis(client: TestClient) -> None:
    run = {
        "id": "run-1",
        "fecha_ejecucion": "2026-12-18T14:00:00Z",
        "ofertas_scrapeadas": 40,
        "ofertas_filtradas": 10,
        "ofertas_nuevas": 1,
        "duracion_segundos": 9.5,
        "estado": "ok",
    }
    assert client.post("/runs", json=run).status_code == 200
    assert client.post("/runs", json=run).status_code == 200  # upsert
    assert len(client.get("/runs").json()) == 1
    client.post("/save", json={"ofertas": [_oferta(1)]})

    kpis = client.get("/kpis").json()
    assert kpis["total_ofertas"] == 1
    assert kpis["tasa_filtrado"] == 0.25
    assert kpis["estado_pipeline"] == "ok"


def test_run_with_inconsistent_counts_is_422(client: TestClient) -> None:
    run = {
        "id": "run-x",
        "fecha_ejecucion": "2026-12-18T14:00:00Z",
        "ofertas_scrapeadas": 5,
        "ofertas_filtradas": 10,
        "ofertas_nuevas": 0,
        "duracion_segundos": 1,
        "estado": "ok",
    }
    response = client.post("/runs", json=run)
    assert response.status_code == 422
    assert "ofertas_filtradas" in response.json()["error"]
