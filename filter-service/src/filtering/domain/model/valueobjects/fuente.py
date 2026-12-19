from __future__ import annotations

from enum import Enum


class Fuente(str, Enum):
    """Portal de origen de la oferta."""

    PRACTICAS_PE = "practicas_pe"
    BUMERAN = "bumeran"
