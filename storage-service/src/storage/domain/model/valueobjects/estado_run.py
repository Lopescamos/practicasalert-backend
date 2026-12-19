from __future__ import annotations

from enum import Enum


class EstadoRun(str, Enum):
    """Resultado de una ejecución del pipeline reportado por n8n."""

    OK = "ok"
    ERROR = "error"
