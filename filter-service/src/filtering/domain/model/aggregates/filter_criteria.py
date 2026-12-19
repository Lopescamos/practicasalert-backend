from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from filtering.domain.model.entities.oferta_candidata import OfertaCandidata
from filtering.domain.model.valueobjects.keyword import Keyword
from filtering.domain.model.valueobjects.score import Score


@dataclass(frozen=True)
class FilterCriteria:
    """
    Perfil técnico del candidato. Regla de relevancia:
    ``score = keywords presentes en (titulo + descripcion) / total de keywords``,
    redondeado a 3 decimales. Una oferta es relevante si ``score >= min_score``.
    """

    keywords: tuple[Keyword, ...]
    min_score: Score

    @classmethod
    def create(cls, keywords: Iterable[str], min_score: float) -> FilterCriteria:
        unique: dict[str, Keyword] = {}
        for raw in keywords:
            kw = Keyword(raw)
            unique.setdefault(kw.value, kw)
        return cls(keywords=tuple(unique.values()), min_score=Score(min_score))

    def override(
        self, *, keywords: Iterable[str] | None = None, min_score: float | None = None
    ) -> FilterCriteria:
        return FilterCriteria.create(
            keywords if keywords is not None else (k.value for k in self.keywords),
            min_score if min_score is not None else self.min_score.value,
        )

    def relevance_of(self, oferta: OfertaCandidata) -> Score:
        if not self.keywords:
            return Score(0.0)
        text = oferta.searchable_text()
        hits = sum(1 for kw in self.keywords if kw.appears_in(text))
        return Score(round(hits / len(self.keywords), 3))

    def apply(self, ofertas: Iterable[OfertaCandidata]) -> list[OfertaCandidata]:
        """Puntúa, descarta las no relevantes y ordena de mayor a menor score (orden estable)."""
        scored = [o.with_score(self.relevance_of(o)) for o in ofertas]
        relevantes = [o for o in scored if o.score.value >= self.min_score.value]
        return sorted(relevantes, key=lambda o: o.score.value, reverse=True)
