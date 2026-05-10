"""Spanish legal text scraper using the BOE API.

Source: https://www.boe.es — Boletín Oficial del Estado
API: https://www.boe.es/datosabiertos/
Covers: Spanish legislation and consolidated texts.
"""

from __future__ import annotations

import logging
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_API_BASE = "https://www.boe.es/datosabiertos/api"
_BOE_BASE = "https://www.boe.es"

_DEPARTMENTS = [
    "jefatura-del-estado",
    "tribunal-constitucional",
    "ministerio-de-justicia",
]


class SpainScraper(BaseScraper):
    """Scrapes Spanish legislation from the BOE open data API."""

    def __init__(self) -> None:
        super().__init__(region=Region.SPAIN, request_delay=1.5)
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        total = 0

        async for result in self._scrape_consolidated():
            yield result
            total += 1

        async for result in self._scrape_recent_legislation():
            yield result
            total += 1

        logger.info("Spain: completed with %d documents", total)

    async def _scrape_consolidated(self) -> AsyncIterator[ScrapeResult]:
        """Scrape consolidated legislation texts (leyes consolidadas)."""
        offset = 0
        page_size = 50
        scraped = 0

        while True:
            url = f"{_API_BASE}/legislacion-consolidada/buscar?offset={offset}&limit={page_size}"
            try:
                resp = await self._rate_limited_get(
                    url, headers={"Accept": "application/json"}
                )
                data = resp.json()
            except Exception as e:
                logger.warning("BOE consolidated fetch failed at offset %d: %s", offset, e)
                break

            items = data.get("data", {}).get("items", [])
            if not items:
                break

            for item in items:
                doc_id = item.get("identificador", "")
                title = item.get("titulo", doc_id)
                pdf_url = item.get("url_pdf", "")
                htm_url = item.get("url_htm", "")

                content_url = htm_url or f"{_BOE_BASE}/buscar/act.php?id={doc_id}"

                try:
                    resp = await self._rate_limited_get(content_url)
                    text = self._normalizer.normalize_html(resp.text)

                    if not text.strip() or len(text) < 100:
                        continue

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=ContentType.STATUTE,
                        source_url=content_url,
                        language="es",
                        region=Region.SPAIN,
                        metadata={"boe_id": doc_id},
                    )
                    scraped += 1

                    if scraped % 25 == 0:
                        logger.info("Spain consolidated: scraped %d", scraped)

                except Exception as e:
                    logger.debug("Spain: failed to fetch %s: %s", doc_id, e)
                    continue

            offset += page_size

    async def _scrape_recent_legislation(self) -> AsyncIterator[ScrapeResult]:
        """Scrape recent legislation from BOE summaries."""
        scraped = 0

        for dept in _DEPARTMENTS:
            url = f"{_API_BASE}/boe/dias/ultimo/{dept}"
            try:
                resp = await self._rate_limited_get(
                    url, headers={"Accept": "application/json"}
                )
                data = resp.json()
            except Exception as e:
                logger.debug("Spain recent %s failed: %s", dept, e)
                continue

            items = data.get("data", {}).get("items", [])
            for item in items:
                doc_id = item.get("identificador", "")
                title = item.get("titulo", doc_id)
                htm_url = item.get("url_htm", "")

                if not htm_url:
                    continue

                try:
                    resp = await self._rate_limited_get(htm_url)
                    text = self._normalizer.normalize_html(resp.text)

                    if not text.strip() or len(text) < 100:
                        continue

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=ContentType.REGULATION,
                        source_url=htm_url,
                        language="es",
                        region=Region.SPAIN,
                        metadata={"boe_id": doc_id, "department": dept},
                    )
                    scraped += 1

                except Exception as e:
                    logger.debug("Spain: failed to fetch %s: %s", doc_id, e)
                    continue

        logger.info("Spain recent legislation: scraped %d", scraped)
