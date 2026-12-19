from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from scraper.domain.model.entities.oferta_scrapeada import OfertaScrapeada
from scraper.domain.model.events.scrape_completed_event import ScrapeCompletedEvent
from scraper.domain.model.valueobjects.fuente import Fuente
from scraper.kernel.domain import AbstractDomainAggregateRoot


@dataclass
class ScrapeResult(AbstractDomainAggregateRoot):
    """
    Resultado de un ciclo de scraping. Invariantes:
    - una misma oferta (mismo id) aparece una sola vez aunque la publiquen dos portales
      o se repita en la misma página;
    - la caída de una fuente se registra, nunca invalida lo obtenido de las demás.
    """

    started_at: datetime
    _ofertas: dict[str, OfertaScrapeada] = field(default_factory=dict)
    _por_fuente: dict[Fuente, int] = field(default_factory=dict)
    fuentes_fallidas: dict[Fuente, str] = field(default_factory=dict)
    completed_at: datetime | None = None

    @classmethod
    def start(cls, at: datetime) -> ScrapeResult:
        return cls(started_at=at)

    def add_ofertas(self, fuente: Fuente, ofertas: list[OfertaScrapeada]) -> None:
        self._ensure_open()
        agregadas = 0
        for oferta in ofertas:
            if oferta.id.value not in self._ofertas:
                self._ofertas[oferta.id.value] = oferta
                agregadas += 1
        self._por_fuente[fuente] = self._por_fuente.get(fuente, 0) + agregadas

    def record_failure(self, fuente: Fuente, reason: str) -> None:
        self._ensure_open()
        self.fuentes_fallidas[fuente] = reason

    def complete(self, at: datetime) -> None:
        self._ensure_open()
        self.completed_at = at
        self._register_event(
            ScrapeCompletedEvent(
                total_ofertas=len(self._ofertas),
                por_fuente={f.value: n for f, n in self._por_fuente.items()},
                fuentes_fallidas={f.value: r for f, r in self.fuentes_fallidas.items()},
                completed_at=at,
            )
        )

    @property
    def ofertas(self) -> list[OfertaScrapeada]:
        return list(self._ofertas.values())

    def _ensure_open(self) -> None:
        if self.completed_at is not None:
            raise ValueError("[ScrapeResult] result is already completed")
