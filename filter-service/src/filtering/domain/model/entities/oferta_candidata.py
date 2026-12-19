from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime

from filtering.domain.model.valueobjects.fuente import Fuente
from filtering.domain.model.valueobjects.score import Score


@dataclass(frozen=True, slots=True)
class OfertaCandidata:
    """Oferta a evaluar contra el perfil. El filtro solo le agrega ``score``."""

    id: str
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: str
    descripcion: str
    fuente: Fuente
    score: Score | None = None

    def searchable_text(self) -> str:
        return f"{self.titulo} {self.descripcion}".lower()

    def with_score(self, score: Score) -> OfertaCandidata:
        return replace(self, score=score)
