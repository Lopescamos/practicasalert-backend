from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from storage.domain.model.valueobjects.fuente import Fuente


class OfertaInResource(BaseModel):
    """Oferta tal como la produce scraper-service (contrato canónico ``OfertaIn``)."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1, max_length=64, description="sha1(url)[:24]")
    titulo: str = Field(..., min_length=1, max_length=512)
    empresa: str = Field(..., min_length=1, max_length=256)
    fecha_publicacion: datetime
    url: HttpUrl
    descripcion: str = Field(default="", max_length=10_000)
    fuente: Fuente
    score: float | None = Field(default=None, ge=0.0, le=1.0)


class OfertaResource(BaseModel):
    """Oferta persistida: ``OfertaIn`` + campos de ciclo de vida."""

    id: str
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: str
    descripcion: str
    fuente: Fuente
    score: float | None
    fecha_deteccion: datetime
    notificada: bool
    fecha_notificacion: datetime | None


class CheckRequestResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ids: list[str]


class CheckResponseResource(BaseModel):
    nuevos: list[str]
    existentes: list[str]


class SaveRequestResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ofertas: list[OfertaInResource]


class SaveResponseResource(BaseModel):
    guardadas: int
    ofertas: list[OfertaResource]


class OfertaNotificadaResource(BaseModel):
    status: str = "ok"
    oferta_id: str
