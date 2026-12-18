from __future__ import annotations

import pytest

from storage.domain.model.valueobjects.oferta_id import OfertaId
from storage.domain.model.valueobjects.oferta_url import OfertaUrl
from storage.domain.model.valueobjects.score import Score


def test_oferta_id_from_url_is_deterministic_sha1_prefix() -> None:
    a = OfertaId.from_url("https://www.practicas.pe/oferta/1")
    b = OfertaId.from_url("https://www.practicas.pe/oferta/1")
    assert a == b
    assert len(a.value) == 24


@pytest.mark.parametrize("value", ["", "   ", "x" * 65])
def test_oferta_id_rejects_invalid(value: str) -> None:
    with pytest.raises(ValueError):
        OfertaId(value)


@pytest.mark.parametrize("value", [-0.01, 1.01])
def test_score_must_be_between_zero_and_one(value: float) -> None:
    with pytest.raises(ValueError):
        Score(value)


def test_url_must_be_absolute() -> None:
    with pytest.raises(ValueError):
        OfertaUrl("/oferta/1")
