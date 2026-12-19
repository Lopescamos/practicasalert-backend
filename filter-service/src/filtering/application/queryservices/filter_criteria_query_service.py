from __future__ import annotations

from typing import Protocol

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria
from filtering.domain.model.queries.get_filter_criteria_query import GetFilterCriteriaQuery


class FilterCriteriaQueryService(Protocol):
    async def get(self, query: GetFilterCriteriaQuery) -> FilterCriteria: ...
