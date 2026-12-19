from __future__ import annotations

from typing import Protocol

from storage.domain.model.queries.get_dashboard_kpis_query import GetDashboardKpisQuery
from storage.domain.model.valueobjects.dashboard_kpis import DashboardKpis


class DashboardQueryService(Protocol):
    async def get_kpis(self, query: GetDashboardKpisQuery) -> DashboardKpis: ...
