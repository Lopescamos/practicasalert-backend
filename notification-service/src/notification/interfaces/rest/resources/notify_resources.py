from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict

from notification.interfaces.rest.resources.oferta_resources import OfertaInResource


class NotifyRequestResource(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ofertas: list[OfertaInResource]


class NotifyResponseResource(BaseModel):
    status: str = "ok"
    enviadas: int
    no_marcadas: list[str]
    telegram_response: dict[str, Any]
