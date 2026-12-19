from __future__ import annotations

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria
from filtering.domain.model.queries.get_filter_criteria_query import GetFilterCriteriaQuery
from filtering.domain.repositories.filter_criteria_repository import FilterCriteriaRepository


class FilterCriteriaQueryServiceImpl:
    def __init__(self, criteria_repository: FilterCriteriaRepository) -> None:
        self._criteria_repository = criteria_repository

    async def get(self, query: GetFilterCriteriaQuery) -> FilterCriteria:
        return await self._criteria_repository.get_current()
