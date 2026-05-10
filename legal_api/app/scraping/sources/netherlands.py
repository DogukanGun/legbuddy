"""Dutch legal text scraper from wetten.overheid.nl.

Source: https://wetten.overheid.nl — official Dutch legislation portal
Provides XML bulk access and individual law retrieval.
"""

from __future__ import annotations

import logging
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_BASE_URL = "https://wetten.overheid.nl"
_XML_BASE = "https://wetten.overheid.nl/xml.php"

_MAJOR_LAWS = [
    ("BWBR0005289", "Burgerlijk Wetboek Boek 1"),
    ("BWBR0003045", "Burgerlijk Wetboek Boek 2"),
    ("BWBR0005291", "Burgerlijk Wetboek Boek 3"),
    ("BWBR0005290", "Burgerlijk Wetboek Boek 4"),
    ("BWBR0005288", "Burgerlijk Wetboek Boek 5"),
    ("BWBR0005289", "Burgerlijk Wetboek Boek 6"),
    ("BWBR0005252", "Burgerlijk Wetboek Boek 7"),
    ("BWBR0006000", "Burgerlijk Wetboek Boek 8"),
    ("BWBR0001854", "Wetboek van Strafrecht"),
    ("BWBR0001903", "Wetboek van Strafvordering"),
    ("BWBR0001827", "Wetboek van Burgerlijke Rechtsvordering"),
    ("BWBR0011823", "Algemene wet bestuursrecht"),
    ("BWBR0002226", "Grondwet"),
    ("BWBR0002471", "Algemene wet inzake rijksbelastingen"),
    ("BWBR0002629", "Wet op de loonbelasting 1964"),
    ("BWBR0011353", "Wet inkomstenbelasting 2001"),
    ("BWBR0002320", "Wet op de vennootschapsbelasting 1969"),
    ("BWBR0002093", "Handelsregisterwet 2007"),
    ("BWBR0005537", "Arbeidsomstandighedenwet"),
    ("BWBR0003906", "Wet op het financieel toezicht"),
]


class NetherlandsScraper(BaseScraper):
    """Scrapes Dutch legislation from wetten.overheid.nl."""

    def __init__(self) -> None:
        super().__init__(region=Region.NETHERLANDS, request_delay=1.5)
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        total = 0
        seen_bwbr = set()

        for bwbr_id, title in _MAJOR_LAWS:
            if bwbr_id in seen_bwbr:
                continue
            seen_bwbr.add(bwbr_id)

            try:
                xml_url = f"{_XML_BASE}?regelingID={bwbr_id}"
                resp = await self._rate_limited_get(xml_url)
                xml_content = resp.text

                text = self._normalizer.normalize_xml(xml_content)

                if not text.strip() or len(text) < 200:
                    html_url = f"{_BASE_URL}/{bwbr_id}/geldendedatum"
                    resp = await self._rate_limited_get(html_url)
                    text = self._normalizer.normalize_html(resp.text)

                if not text.strip() or len(text) < 200:
                    logger.debug("Netherlands: empty content for %s", title)
                    continue

                yield ScrapeResult(
                    title=title,
                    text=text,
                    content_type=ContentType.STATUTE,
                    source_url=f"{_BASE_URL}/{bwbr_id}",
                    language="nl",
                    region=Region.NETHERLANDS,
                    metadata={"bwbr_id": bwbr_id},
                )
                total += 1
                logger.info("Netherlands: scraped %s", title)

            except Exception as e:
                logger.warning("Netherlands: failed to fetch %s (%s): %s", title, bwbr_id, e)
                continue

        logger.info("Netherlands: completed with %d documents", total)
