from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class OfertasCheckResult:
    """Separación de un lote de ids en nuevos (orden original) y existentes (ordenados)."""

    nuevos: list[str]
    existentes: list[str]
