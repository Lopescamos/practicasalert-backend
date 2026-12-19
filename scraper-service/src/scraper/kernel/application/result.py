from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")
E = TypeVar("E")


@dataclass(frozen=True, slots=True)
class Success(Generic[T]):
    value: T


@dataclass(frozen=True, slots=True)
class Failure(Generic[E]):
    error: E


Result = Success[T] | Failure[E]


@dataclass(frozen=True, slots=True)
class ApplicationError:
    """Error de aplicación. ``interfaces`` lo traduce a HTTP; aquí no se conocen códigos HTTP."""

    code: str
    detail: str

    @staticmethod
    def validation_error(field: str, detail: str) -> ApplicationError:
        return ApplicationError(code="validation_error", detail=f"{field}: {detail}")

    @staticmethod
    def not_found(aggregate: str, id_: str) -> ApplicationError:
        return ApplicationError(code="not_found", detail=f"{aggregate} '{id_}' no existe")

    @staticmethod
    def business_rule_violation(aggregate: str, rule: str) -> ApplicationError:
        return ApplicationError(code="business_rule_violation", detail=f"{aggregate}: {rule}")

    @staticmethod
    def unavailable(dependency: str, detail: str) -> ApplicationError:
        return ApplicationError(code="unavailable", detail=f"{dependency}: {detail}")

    @staticmethod
    def unexpected(operation: str, detail: str) -> ApplicationError:
        return ApplicationError(
            code="unexpected", detail=f"error inesperado en {operation}: {detail}"
        )
