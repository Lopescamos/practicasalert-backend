from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.domain.model.valueobjects.oferta_id import OfertaId
from scraper.domain.model.valueobjects.oferta_url import OfertaUrl

MAX_TITULO = 512
MAX_EMPRESA = 256


@dataclass(frozen=True, slots=True)
class OfertaScrapeada:
    """Oferta tal como se extrajo de un portal, normalizada y con identidad estable."""

    id: OfertaId
    titulo: str
    empresa: str
    fecha_publicacion: datetime
    url: OfertaUrl
    descripcion: str
    fuente: Fuente

    @classmethod
    def from_listing(
        cls,
        *,
        titulo: str,
        empresa: str,
        url: str,
        fuente: Fuente,
        fecha_publicacion: datetime,
        descripcion: str = "",
    ) -> OfertaScrapeada:
        titulo, empresa = titulo.strip(), empresa.strip()
        if not titulo:
            raise ValueError("[OfertaScrapeada] titulo cannot be empty")
        if not empresa:
            raise ValueError("[OfertaScrapeada] empresa cannot be empty")
        oferta_url = OfertaUrl(url.strip())
        return cls(
            id=OfertaId.from_url(oferta_url.value),
            titulo=titulo[:MAX_TITULO],
            empresa=empresa[:MAX_EMPRESA],
            fecha_publicacion=fecha_publicacion,
            url=oferta_url,
            descripcion=descripcion[:10_000],
            fuente=fuente,
        )
