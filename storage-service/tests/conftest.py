from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from storage.domain.model.commands.register_ofertas_command import NuevaOfertaData

NOW = datetime(2026, 12, 18, 15, 0, tzinfo=UTC)


@pytest.fixture
def now() -> datetime:
    return NOW


@pytest.fixture
def clock():
    return lambda: NOW


def make_data(
    n: int = 1, *, fuente: str = "practicas_pe", score: float | None = 0.8
) -> NuevaOfertaData:
    return NuevaOfertaData(
        id=f"id-{n:03d}",
        titulo=f"Practicante de Datos {n}",
        empresa=f"Empresa {n}",
        fecha_publicacion=NOW - timedelta(hours=10),
        url=f"https://www.practicas.pe/oferta/{n}",
        descripcion="Python, SQL y ETL",
        fuente=fuente,
        score=score,
    )


@pytest.fixture
def nueva_oferta() -> NuevaOfertaData:
    return make_data(1)
