"""Italian legal text scraper from normattiva.it.

Source: https://www.normattiva.it — the official Italian legislation portal.
No public API is available; this scraper fetches legislation HTML pages
and extracts structured article content.
"""

from __future__ import annotations

import logging
import re
from typing import AsyncIterator

from app.scraping.base import BaseScraper, ContentType, Region, ScrapeResult
from app.scraping.normalizer import TextNormalizer

logger = logging.getLogger(__name__)

_BASE_URL = "https://www.normattiva.it"
_SEARCH_URL = f"{_BASE_URL}/ricerca/avanzata/0"

_MAJOR_LAWS = [
    ("012.030.0262", "Codice Civile"),
    ("012.030.0930", "Codice Penale"),
    ("012.030.1150", "Codice di Procedura Civile"),
    ("012.030.1151", "Codice di Procedura Penale"),
    ("012.073.0001", "Costituzione della Repubblica Italiana"),
    ("012.030.2286", "Codice della Strada"),
    ("012.030.2697", "Testo Unico sull'Immigrazione"),
    ("012.030.2835", "Codice del Consumo"),
    ("012.030.2891", "Codice dell'Amministrazione Digitale"),
    ("012.030.3066", "Codice del Processo Amministrativo"),
]


class ItalyScraper(BaseScraper):
    """Scrapes major Italian legal codes from normattiva.it."""

    def __init__(self) -> None:
        super().__init__(region=Region.ITALY, request_delay=2.0)
        self._normalizer = TextNormalizer()

    async def scrape(self) -> AsyncIterator[ScrapeResult]:
        total = 0

        for urn_code, title in _MAJOR_LAWS:
            try:
                url = f"{_BASE_URL}/uri-res/N2Ls?urn:nir:stato:{_urn_slug(title)}:vigente"
                resp = await self._rate_limited_get(url)
                html = resp.text
            except Exception:
                try:
                    url = f"{_BASE_URL}/atto/caricaDettaglioAtto?atto.dataPubblicazioneGazzetta=&atto.codiceRedazionale={urn_code}"
                    resp = await self._rate_limited_get(url)
                    html = resp.text
                except Exception as e:
                    logger.warning("Italy: failed to fetch %s: %s", title, e)
                    continue

            text = self._normalizer.normalize_html(html)
            if not text.strip() or len(text) < 200:
                logger.debug("Italy: empty or too short content for %s", title)
                continue

            yield ScrapeResult(
                title=title,
                text=text,
                content_type=ContentType.STATUTE,
                source_url=url,
                language="it",
                region=Region.ITALY,
                metadata={"urn_code": urn_code},
            )
            total += 1
            logger.info("Italy: scraped %s", title)

        logger.info("Italy: completed with %d documents", total)


def _urn_slug(title: str) -> str:
    """Convert Italian law title to a URN-compatible slug."""
    slug = title.lower()
    slug = re.sub(r"[^a-z0-9\s]", "", slug)
    slug = re.sub(r"\s+", ".", slug)
    return slug
