from __future__ import annotations

from typing import Protocol

from scraper.domain.model.aggregates.scrape_result import ScrapeResult
from scraper.domain.model.commands.run_scrape_command import RunScrapeCommand
from scraper.kernel.application.result import ApplicationError, Result


class ScrapeCommandService(Protocol):
    async def run(self, command: RunScrapeCommand) -> Result[ScrapeResult, ApplicationError]: ...
