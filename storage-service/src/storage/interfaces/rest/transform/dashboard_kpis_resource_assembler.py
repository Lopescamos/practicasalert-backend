from __future__ import annotations

from storage.domain.model.valueobjects.dashboard_kpis import DashboardKpis
from storage.interfaces.rest.resources.dashboard_kpis_resource import DashboardKpisResource


class DashboardKpisResourceAssembler:
    @staticmethod
    def to_resource(kpis: DashboardKpis) -> DashboardKpisResource:
        return DashboardKpisResource(
            total_ofertas=kpis.total_ofertas,
            nuevas_hoy=kpis.nuevas_hoy,
            tasa_filtrado=kpis.tasa_filtrado,
            latencia_media_horas=kpis.latencia_media_horas,
            score_promedio=kpis.score_promedio,
            ultima_ejecucion=kpis.ultima_ejecucion,
            estado_pipeline=kpis.estado_pipeline.value,
        )
