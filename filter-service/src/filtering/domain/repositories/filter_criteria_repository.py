from __future__ import annotations

from typing import Protocol

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria


class FilterCriteriaRepository(Protocol):
    """Hoy lee del entorno; mañana podría persistirse para editarlo desde el frontend."""

    async def get_current(self) -> FilterCriteria: ...
