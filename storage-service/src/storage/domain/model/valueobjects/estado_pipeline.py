from __future__ import annotations

from enum import Enum


class EstadoPipeline(str, Enum):
    """Semáforo de salud del pipeline que muestra el dashboard."""

    OK = "ok"
    WARNING = "warning"
    ERROR = "error"
