from __future__ import annotations

from bs4 import Tag

from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.infrastructure.sources.html_source import HtmlListingSource


class BumeranSource(HtmlListingSource):
    """Selectores observados en bumeran.com.pe."""

    fuente = Fuente.BUMERAN
    base_url = "https://www.bumeran.com.pe"
    card_selector = "article, .sc-aviso, [data-id-aviso]"
    titulo_selector = "h2, [data-testid='titulo']"
    empresa_selector = "h3, [data-testid='empresa'], .company"

    def _descripcion(self, card: Tag) -> str:
        el = card.select_one("[data-testid='descripcion'], p")
        return el.get_text(" ", strip=True) if el else ""
