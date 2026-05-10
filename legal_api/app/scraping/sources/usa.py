"""USA legal text scrapers.

Sources:
- GovInfo API (api.govinfo.gov) for federal legislation (USCODE), regulations (CFR)
- CourtListener API (courtlistener.com) for court opinions
"""

from __future__ import annotations

import logging
import os
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_GOVINFO_BASE = "https://api.govinfo.gov"
_COURTLISTENER_BASE = "https://www.courtlistener.com/api/rest/v4"


class GovInfoScraper(BaseScraper):
    """Scrapes US federal legislation and regulations from GovInfo API.

    Requires GOVINFO_API_KEY env var (free from api.data.gov).
    Collections: USCODE (US Code), CFR (Code of Federal Regulations).
    """

    def __init__(self) -> None:
        super().__init__(region=Region.USA, request_delay=0.1)
        self._api_key = os.getenv("GOVINFO_API_KEY", "")
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        if not self._api_key:
            logger.error("GOVINFO_API_KEY not set, skipping GovInfo scraper")
            return

        async for result in self._scrape_collection("USCODE", ContentType.STATUTE):
            yield result
        async for result in self._scrape_collection("CFR", ContentType.REGULATION):
            yield result

    async def _scrape_collection(
        self, collection: str, content_type: ContentType
    ) -> AsyncIterator[ScrapeResult]:
        offset = 0
        page_size = 100
        total_scraped = 0

        while True:
            url = (
                f"{_GOVINFO_BASE}/collections/{collection}/"
                f"?offset={offset}&pageSize={page_size}&api_key={self._api_key}"
            )
            try:
                resp = await self._rate_limited_get(url)
                data = resp.json()
            except Exception as e:
                logger.error("GovInfo collection %s fetch failed at offset %d: %s", collection, offset, e)
                break

            packages = data.get("packages", [])
            if not packages:
                break

            for pkg in packages:
                package_id = pkg.get("packageId", "")
                title = pkg.get("title", package_id)

                try:
                    htm_url = (
                        f"{_GOVINFO_BASE}/packages/{package_id}/htm"
                        f"?api_key={self._api_key}"
                    )
                    content_resp = await self._rate_limited_get(htm_url)
                    html_content = content_resp.text

                    text = self._normalizer.normalize_html(html_content)
                    if not text.strip():
                        continue

                    yield ScrapeResult(
                        title=title,
                        text=text,
                        content_type=content_type,
                        source_url=f"https://www.govinfo.gov/app/details/{package_id}",
                        language="en",
                        region=Region.USA,
                        metadata={
                            "package_id": package_id,
                            "collection": collection,
                        },
                    )
                    total_scraped += 1

                    if total_scraped % 50 == 0:
                        logger.info("GovInfo %s: scraped %d documents", collection, total_scraped)

                except Exception as e:
                    logger.warning("GovInfo: failed to fetch package %s: %s", package_id, e)
                    continue

            next_page = data.get("nextPage")
            if not next_page:
                break
            offset += page_size

        logger.info("GovInfo %s: completed with %d documents", collection, total_scraped)


class CourtListenerScraper(BaseScraper):
    """Scrapes US court opinions from CourtListener REST API.

    Optionally set COURTLISTENER_API_TOKEN env var for higher rate limits.
    """

    def __init__(self) -> None:
        super().__init__(region=Region.USA, request_delay=0.5)
        self._token = os.getenv("COURTLISTENER_API_TOKEN", "")
        self._normalizer = TextNormalizer()

    async def _get_headers(self) -> dict:
        headers = {}
        if self._token:
            headers["Authorization"] = f"Token {self._token}"
        return headers

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        url = f"{_COURTLISTENER_BASE}/opinions/?order_by=-date_created&page_size=20"
        total_scraped = 0
        headers = await self._get_headers()

        while url:
            try:
                resp = await self._rate_limited_get(url, headers=headers)
                data = resp.json()
            except Exception as e:
                logger.error("CourtListener fetch failed: %s", e)
                break

            results = data.get("results", [])
            for opinion in results:
                try:
                    html_text = opinion.get("html_with_citations", "") or opinion.get("html", "") or ""
                    plain_text = opinion.get("plain_text", "") or ""

                    if html_text:
                        text = self._normalizer.normalize_html(html_text)
                    elif plain_text:
                        text = plain_text
                    else:
                        continue

                    if not text.strip():
                        continue

                    case_name = opinion.get("case_name", "") or ""
                    opinion_id = opinion.get("id", "")
                    court = opinion.get("court", "") or ""
                    date_filed = opinion.get("date_filed", "") or ""

                    yield ScrapeResult(
                        title=case_name or f"Opinion {opinion_id}",
                        text=text,
                        content_type=ContentType.COURT_DECISION,
                        source_url=f"https://www.courtlistener.com/opinion/{opinion_id}/",
                        language="en",
                        region=Region.USA,
                        metadata={
                            "opinion_id": str(opinion_id),
                            "court": court,
                            "date_filed": date_filed,
                        },
                    )
                    total_scraped += 1

                    if total_scraped % 100 == 0:
                        logger.info("CourtListener: scraped %d opinions", total_scraped)

                except Exception as e:
                    logger.warning("CourtListener: failed to parse opinion: %s", e)
                    continue

            url = data.get("next")

        logger.info("CourtListener: completed with %d opinions", total_scraped)
