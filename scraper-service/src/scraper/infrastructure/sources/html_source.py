from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup, Tag

from scraper.application.internal.outboundservices.sources.raw_listing import RawListing
from scraper.domain.model.valueobjects.fuente import Fuente

ClientFactory = Callable[[], httpx.AsyncClient]


class HtmlListingSource(ABC):
    """
    Base de los adaptadores HTML: descarga la página, recorre las cards con selectores
    tolerantes y omite las que no se pueden leer. Cada portal define sus selectores.
    """

    fuente: Fuente
    base_url: str
    card_selector: str
    titulo_selector: str
    empresa_selector: str

    def __init__(self, url: str, client_factory: ClientFactory) -> None:
        self._url = url
        self._client_factory = client_factory

    async def fetch(self) -> list[RawListing]:
        async with self._client_factory() as client:
            response = await client.get(self._url)
            response.raise_for_status()
            return self.parse(response.text)

    def parse(self, html: str) -> list[RawListing]:
        soup = BeautifulSoup(html, "lxml")
        listings: list[RawListing] = []
        for card in soup.select(self.card_selector):
            try:
                listing = self._parse_card(card)
            except Exception:  # noqa: BLE001 — una card rota no tumba el scrape
                continue
            if listing is not None:
                listings.append(listing)
        return listings

    def _parse_card(self, card: Tag) -> RawListing | None:
        link = card.select_one("a[href]")
        titulo = card.select_one(self.titulo_selector)
        empresa = card.select_one(self.empresa_selector)
        if not (link and titulo and empresa):
            return None
        href = str(link.get("href", "")).strip()
        return RawListing(
            titulo=titulo.get_text(strip=True),
            empresa=empresa.get_text(strip=True),
            url=urljoin(self.base_url, href),
            descripcion=self._descripcion(card),
        )

    @abstractmethod
    def _descripcion(self, card: Tag) -> str: ...
