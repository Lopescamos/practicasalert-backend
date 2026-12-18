from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PipelineRunInResource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1, max_length=64)
    fecha_ejecucion: datetime
    ofertas_scrapeadas: int = Field(..., ge=0)
    ofertas_filtradas: int = Field(..., ge=0)
    ofertas_nuevas: int = Field(..., ge=0)
    duracion_segundos: float = Field(..., ge=0.0)
    estado: Literal["ok", "error"] = "ok"


class PipelineRunResource(BaseModel):
    id: str
    fecha_ejecucion: datetime
    ofertas_scrapeadas: int
    ofertas_filtradas: int
    ofertas_nuevas: int
    duracion_segundos: float
    estado: Literal["ok", "error"]
