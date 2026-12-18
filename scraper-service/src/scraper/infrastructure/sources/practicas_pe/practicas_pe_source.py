from __future__ import annotations

from bs4 import Tag

from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.infrastructure.sources.html_source import HtmlListingSource


class PracticasPeSource(HtmlListingSource):
    """Selectores observados en practicas.pe. Si cambia la maquetación, solo se toca aquí."""

    fuente = Fuente.PRACTICAS_PE
    base_url = "https://www.practicas.pe"
    card_selector = "article.job, .job-card, .job-item"
    titulo_selector = "h2, h3, .title"
    empresa_selector = ".company, .employer, .empresa"

    def _descripcion(self, card: Tag) -> str:
        el = card.select_one(".description, .resumen, p")
        return el.get_text(" ", strip=True) if el else ""
