from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetDashboardKpisQuery:
    """Sin parámetros: los KPIs se calculan sobre el estado actual."""
