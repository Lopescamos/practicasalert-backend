from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from notification.domain.model.valueobjects.fuente import Fuente


class OfertaInResource(BaseModel):
    """
    Contrato canónico ``OfertaIn``. Se duplica adrede en los 4 microservicios;
    la fuente de verdad es storage-service (ver CLAUDE.md §3).
    """

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1, max_length=64, description="sha1(url)[:24]")
    titulo: str = Field(..., min_length=1, max_length=512)
    empresa: str = Field(..., min_length=1, max_length=256)
    fecha_publicacion: datetime
    url: HttpUrl
    descripcion: str = Field(default="", max_length=10_000)
    fuente: Fuente
    score: float | None = Field(default=None, ge=0.0, le=1.0)
