from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from storage.application.queryservices.dashboard_query_service import DashboardQueryService
from storage.domain.model.queries.get_dashboard_kpis_query import GetDashboardKpisQuery
from storage.interfaces.rest.resources.dashboard_kpis_resource import DashboardKpisResource
from storage.interfaces.rest.transform.dashboard_kpis_resource_assembler import (
    DashboardKpisResourceAssembler as ResponseMapper,
)

router = APIRouter(tags=["kpis"])


def _query_service(request: Request) -> DashboardQueryService:
    return request.app.state.dashboard_query_service


@router.get("/kpis", response_model=DashboardKpisResource, summary="KPIs operativos del pipeline")
async def kpis(service: DashboardQueryService = Depends(_query_service)) -> DashboardKpisResource:
    return ResponseMapper.to_resource(await service.get_kpis(GetDashboardKpisQuery()))
