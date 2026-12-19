from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from filtering.interfaces.rest.resources.oferta_resources import OfertaInResource


class FilterRequestResource(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ofertas: list[OfertaInResource]
    keywords: list[str] | None = None
    min_score: float | None = Field(default=None, ge=0.0, le=1.0)


class FilterConfigResource(BaseModel):
    keywords: list[str]
    min_score: float
