from __future__ import annotations

import httpx

from scraper.infrastructure.config.settings import Settings


def client_factory(settings: Settings):
    """Cliente HTTP con timeout explícito (regla global: nunca sin tope)."""

    def build() -> httpx.AsyncClient:
        return httpx.AsyncClient(
            timeout=settings.scraper_timeout_seconds,
            headers={"User-Agent": settings.scraper_user_agent},
            follow_redirects=True,
        )

    return build
