from __future__ import annotations

from datetime import timedelta

import pytest

from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.domain.model.valueobjects.estado_pipeline import EstadoPipeline
from storage.domain.services.pipeline_health_policy import PipelineHealthPolicy


def _command(now, **overrides) -> RegisterPipelineRunCommand:
    base = dict(
        id="run-1",
        fecha_ejecucion=now,
        ofertas_scrapeadas=50,
        ofertas_filtradas=10,
        ofertas_nuevas=4,
        duracion_segundos=12.5,
        estado="ok",
    )
    base.update(overrides)
    return RegisterPipelineRunCommand(**base)


def test_filtering_rate(now) -> None:
    run = PipelineRun.register(_command(now))
    assert run.filtering_rate() == pytest.approx(0.2)


def test_filtering_rate_is_zero_without_scraped_offers(now) -> None:
    run = PipelineRun.register(
        _command(now, ofertas_scrapeadas=0, ofertas_filtradas=0, ofertas_nuevas=0)
    )
    assert run.filtering_rate() == 0.0


@pytest.mark.parametrize(
    "overrides",
    [
        {"ofertas_filtradas": 60},
        {"ofertas_nuevas": 11},
        {"ofertas_scrapeadas": -1},
        {"estado": "desconocido"},
    ],
)
def test_register_rejects_inconsistent_counts(now, overrides) -> None:
    with pytest.raises(ValueError):
        PipelineRun.register(_command(now, **overrides))


def test_health_policy(now) -> None:
    ok = PipelineRun.register(_command(now - timedelta(hours=3)))
    stale = PipelineRun.register(_command(now - timedelta(days=3)))
    failed = PipelineRun.register(_command(now, estado="error"))

    assert PipelineHealthPolicy.evaluate(None, now=now) is EstadoPipeline.WARNING
    assert PipelineHealthPolicy.evaluate(ok, now=now) is EstadoPipeline.OK
    assert PipelineHealthPolicy.evaluate(stale, now=now) is EstadoPipeline.WARNING
    assert PipelineHealthPolicy.evaluate(failed, now=now) is EstadoPipeline.ERROR
