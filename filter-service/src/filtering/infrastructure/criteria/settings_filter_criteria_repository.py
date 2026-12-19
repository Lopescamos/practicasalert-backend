from __future__ import annotations

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria
from filtering.domain.repositories.filter_criteria_repository import FilterCriteriaRepository
from filtering.infrastructure.config.settings import Settings


class SettingsFilterCriteriaRepository(FilterCriteriaRepository):
    """Construye el criterio desde FILTER_KEYWORDS / FILTER_MIN_SCORE."""

    def __init__(self, settings: Settings) -> None:
        self._criteria = FilterCriteria.create(settings.filter_keywords, settings.filter_min_score)

    async def get_current(self) -> FilterCriteria:
        return self._criteria
