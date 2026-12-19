from __future__ import annotations

import logging
from typing import NoReturn

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from notification.kernel.application.result import ApplicationError

logger = logging.getLogger(__name__)

_STATUS_FROM_CODE: dict[str, int] = {
    "validation_error": 422,
    "not_found": 404,
    "business_rule_violation": 409,
    "unavailable": 503,
    "unexpected": 500,
}


def raise_from_error(error: ApplicationError) -> NoReturn:
    """Traduce un ``ApplicationError`` a HTTP. Único punto que conoce códigos de estado."""
    raise HTTPException(status_code=_STATUS_FROM_CODE.get(error.code, 500), detail=error.detail)


def register(app: FastAPI) -> None:
    """Formato de error común a los 4 servicios: {"error": "mensaje"}."""

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        detalles = [
            {
                "campo": ".".join(str(p) for p in err.get("loc", ()) if p != "body"),
                "mensaje": err.get("msg", ""),
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={"error": "uno o más campos son inválidos", "detalles": detalles},
        )

    @app.exception_handler(HTTPException)
    async def _http_handler(_: Request, exc: HTTPException) -> JSONResponse:
        message = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        return JSONResponse(status_code=exc.status_code, content={"error": message})

    @app.exception_handler(Exception)
    async def _unhandled_handler(_: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled-error")
        return JSONResponse(status_code=500, content={"error": "error interno del servicio"})
