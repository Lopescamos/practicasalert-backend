from __future__ import annotations

from datetime import timedelta

from storage.application.internal.queryservices.dashboard_query_service_impl import (
    DashboardQueryServiceImpl,
)
from storage.domain.model.aggregates.oferta import Oferta
from storage.domain.model.aggregates.pipeline_run import PipelineRun
from storage.domain.model.commands.register_pipeline_run_command import (
    RegisterPipelineRunCommand,
)
from storage.domain.model.queries.get_dashboard_kpis_query import GetDashboardKpisQuery
from storage.domain.model.valueobjects.estado_pipeline import EstadoPipeline
from tests.conftest import make_data
from tests.unit.application.fakes.fakes import (
    FakeOfertaRepository,
    FakePipelineRunRepository,
    fake_session_factory,
)


async def test_kpis_without_data(clock) -> None:
    service = DashboardQueryServiceImpl(
        fake_session_factory,
        lambda _: FakeOfertaRepository(),
        lambda _: FakePipelineRunRepository(),
        clock,
    )
    kpis = await service.get_kpis(GetDashboardKpisQuery())
    assert kpis.total_ofertas == 0
    assert kpis.estado_pipeline is EstadoPipeline.WARNING
    assert kpis.ultima_ejecucion is None


async def test_kpis_with_data(clock, now) -> None:
    ofertas = FakeOfertaRepository()
    runs = FakePipelineRunRepository()
    for n, score in ((1, 0.6), (2, 1.0)):
        o = Oferta.register(make_data(n, score=score), detected_at=now)
        ofertas.items[o.id.value] = o
    await runs.save(
        PipelineRun.register(
            RegisterPipelineRunCommand(
                id="r1",
                fecha_ejecucion=now - timedelta(hours=1),
                ofertas_scrapeadas=40,
                ofertas_filtradas=10,
                ofertas_nuevas=2,
                duracion_segundos=8.0,
                estado="ok",
            )
        )
    )

    service = DashboardQueryServiceImpl(
        fake_session_factory, lambda _: ofertas, lambda _: runs, clock
    )
    kpis = await service.get_kpis(GetDashboardKpisQuery())

    assert kpis.total_ofertas == 2
    assert kpis.nuevas_hoy == 2
    assert kpis.tasa_filtrado == 0.25
    assert kpis.latencia_media_horas == 10.0
    assert kpis.score_promedio == 0.8
    assert kpis.estado_pipeline is EstadoPipeline.OK
