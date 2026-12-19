from __future__ import annotations

from datetime import UTC, datetime

import pytest

from filtering.domain.model.aggregates.filter_criteria import FilterCriteria
from filtering.domain.model.entities.oferta_candidata import OfertaCandidata
from filtering.domain.model.valueobjects.fuente import Fuente
from filtering.domain.model.valueobjects.keyword import Keyword


def _oferta(titulo: str, descripcion: str = "") -> OfertaCandidata:
    return OfertaCandidata(
        id=titulo,
        titulo=titulo,
        empresa="Acme",
        fecha_publicacion=datetime(2026, 12, 1, tzinfo=UTC),
        url="https://x.pe/" + titulo.replace(" ", "-"),
        descripcion=descripcion,
        fuente=Fuente.BUMERAN,
    )


def test_keywords_are_normalized_and_deduplicated() -> None:
    criteria = FilterCriteria.create(["Python", " python ", "Power   BI"], 0.5)
    assert [k.value for k in criteria.keywords] == ["python", "power bi"]


def test_relevance_is_hits_over_total() -> None:
    criteria = FilterCriteria.create(["python", "sql", "docker", "etl"], 0.5)
    assert criteria.relevance_of(_oferta("Practicante Python", "SQL y ETL")).value == 0.75


def test_apply_filters_and_sorts_desc() -> None:
    criteria = FilterCriteria.create(["python", "sql"], 0.5)
    result = criteria.apply([_oferta("Python"), _oferta("Ventas"), _oferta("Python SQL")])
    assert [o.titulo for o in result] == ["Python SQL", "Python"]
    assert result[0].score.value == 1.0


def test_empty_keywords_score_zero() -> None:
    assert FilterCriteria.create([], 0.0).relevance_of(_oferta("Python")).value == 0.0


def test_override_keeps_unspecified_values() -> None:
    base = FilterCriteria.create(["python"], 0.5)
    assert base.override(min_score=0.9).keywords == base.keywords
    assert base.override(keywords=["sql"]).min_score == base.min_score


def test_invalid_keyword_and_score() -> None:
    with pytest.raises(ValueError):
        Keyword("   ")
    with pytest.raises(ValueError):
        FilterCriteria.create(["python"], 1.5)
